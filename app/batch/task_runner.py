from pathlib import Path
from typing import List, Dict, Optional
from PyQt6.QtCore import QThread, pyqtSignal
from app.core.pdf_core import PDFCore
from app.core.mask_core import apply_mask_to_page
from app.core.ocr_core import OCRCore
from app.core.rule_core import RuleCore
from app.core.document_parser import document_parser
from app.core.excel_exporter import excel_exporter
from app.utils.file_utils import get_output_path
from app.utils.log_utils import setup_logger, log_mask_operation
from app.config.app_config import app_config


class MaskTaskThread(QThread):
    progress = pyqtSignal(int, int)
    finished = pyqtSignal(list)  # 返回成功处理的文件路径列表
    error = pyqtSignal(str)

    def __init__(self, pdf_files: List[Path], rules: List[Dict], output_dir: Path, custom_filename: str = ""):
        super().__init__()
        self._pdf_files = pdf_files
        self._rules = rules
        self._output_dir = output_dir
        self._custom_filename = custom_filename
        self._is_running = False
        self._logger = setup_logger()
        self._ocr = OCRCore()

    def run(self):
        self._is_running = True
        total = len(self._pdf_files)
        success_files = []
        # Excel导出记录列表
        excel_records = []
        
        for i, pdf_path in enumerate(self._pdf_files):
            if not self._is_running:
                break
            try:
                # 处理PDF并获取提取的信息
                record = self._process_pdf(pdf_path)
                if record:
                    excel_records.append(record)
                success_files.append(pdf_path)
                self.progress.emit(i + 1, total)
            except Exception as e:
                self.error.emit(f"Error processing {pdf_path.name}: {str(e)}")
        
        # 导出Excel记录（如果启用）
        if excel_exporter.is_enabled() and excel_records:
            excel_exporter.export_to_excel(excel_records)
        
        self.finished.emit(success_files)

    def _sanitize_filename(self, filename: str) -> str:
        import re
        # 去除或替换 Windows 不允许的文件名字符
        invalid_chars = r'[<>:"/\\|?*]'
        sanitized = re.sub(invalid_chars, '_', filename)
        # 去除换行符、制表符等
        sanitized = sanitized.replace('\n', ' ').replace('\r', '').replace('\t', ' ')
        # 去除首尾空格
        sanitized = sanitized.strip()
        # 如果为空，用默认名称
        if not sanitized:
            sanitized = "output"
        # 限制文件名长度（避免过长）
        if len(sanitized) > 200:
            sanitized = sanitized[:200]
        return sanitized
    
    def _generate_filename_from_config(self, pdf_path: Path, info: Dict[str, Optional[str]]) -> str:
        """根据配置生成文件名"""
        config = app_config.get_filename_config()
        parts = []
        
        # 获取原始文件名（不含后缀）
        original_name = pdf_path.stem
        
        # 根据配置添加各个部分
        if config.get("use_original_filename", True):
            parts.append(original_name)
        
        if config.get("use_title", False) and info.get("title"):
            title = self._sanitize_filename(info["title"])
            parts.append(title)
        
        if config.get("use_subject", False) and info.get("subject"):
            subject = self._sanitize_filename(info["subject"])
            parts.append(subject)
        
        if config.get("use_date", False) and info.get("date"):
            date = self._sanitize_filename(info["date"])
            parts.append(date)
        
        # 如果没有选中任何部分，默认使用原始文件名
        if not parts:
            parts.append(original_name)
        
        # 用下划线连接各个部分
        return "_".join(parts)
    
    def _process_pdf(self, pdf_path: Path) -> Optional[Dict]:
        pdf = PDFCore(pdf_path)
        ok, err = pdf.load()
        if not ok:
            self._logger.error(f"Failed to load {pdf_path.name}: {err}")
            return None
        
        # 提取用于Excel导出的信息（如果启用）
        excel_record = None
        if excel_exporter.is_enabled():
            # 获取PDF第一页的文本行
            try:
                self._logger.info(f"开始提取PDF信息: {pdf_path.name}")
                lines = document_parser.extract_first_page_text(pdf_path)
                
                if lines:
                    self._logger.debug(f"成功提取 {len(lines)} 行文本")
                    # 获取关键词和设置
                    keywords = excel_exporter.get_keywords()
                    include_settings = excel_exporter.get_include_keyword_settings()
                    
                    # 提取各字段
                    title = excel_exporter.extract_value(
                        lines, 
                        keywords.get('title_keywords', []), 
                        include_settings.get('title', False)
                    )
                    self._logger.debug(f"Title提取结果: {title}")
                    
                    name = excel_exporter.extract_value(
                        lines, 
                        keywords.get('name_keywords', []), 
                        include_settings.get('name', False)
                    )
                    self._logger.debug(f"Name提取结果: {name}")
                    
                    date = excel_exporter.extract_value(
                        lines, 
                        keywords.get('date_keywords', []), 
                        include_settings.get('date', False)
                    )
                    self._logger.debug(f"Date提取结果: {date}")
                    
                    our_ref = excel_exporter.extract_value(
                        lines, 
                        keywords.get('our_ref_keywords', []), 
                        include_settings.get('our_ref', False)
                    )
                    self._logger.debug(f"Our Reference提取结果: {our_ref}")
                    
                    tfn = excel_exporter.extract_tfn_value(lines)
                    self._logger.debug(f"TFN提取结果: {tfn}")
                    
                    # 获取当前时间
                    from datetime import datetime
                    processing_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    
                    excel_record = {
                        "Title": title or "",
                        "Name": name or "",
                        "Date": date or "",
                        "TFN": tfn or "",
                        "Our Reference": our_ref or "",
                        "Processing Time": processing_time
                    }
                    
                    self._logger.info(f"Excel记录提取成功: {excel_record}")
                else:
                    self._logger.warning(f"无法从 {pdf_path.name} 提取文本内容")
                    # 即使没有提取到内容，也生成一条记录（记录文件名和空值）
                    from datetime import datetime
                    processing_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    excel_record = {
                        "Title": f"[无法提取] {pdf_path.name}",
                        "Name": "",
                        "Date": "",
                        "TFN": "",
                        "Our Reference": "",
                        "Processing Time": processing_time
                    }
                    self._logger.info(f"生成空记录: {excel_record}")
            except Exception as e:
                self._logger.error(f"提取Excel记录失败: {pdf_path.name}, 错误: {e}", exc_info=True)
                # 发生异常时也生成一条记录
                from datetime import datetime
                processing_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                excel_record = {
                    "Title": f"[提取失败] {pdf_path.name}",
                    "Name": "",
                    "Date": "",
                    "TFN": "",
                    "Our Reference": "",
                    "Processing Time": processing_time
                }
                self._logger.info(f"生成错误记录: {excel_record}")
        
        # 从 PDF 提取标题、主体和日期信息用于文件名生成
        pdf_info = document_parser.extract_info_from_pdf(pdf_path)
        
        # 获取原文件名（不含后缀）
        original_filename = pdf_path.stem
        counter = 1
        sanitized_name = original_filename
        
        if self._custom_filename:
            # 用户输入了自定义文件名，优先使用
            sanitized_name = self._sanitize_filename(self._custom_filename)
            # 原文件名_自定义文件名.pdf
            final_filename = f"{original_filename}_{sanitized_name}"
            output_path = self._output_dir / f"{final_filename}.pdf"
            # 检查文件是否存在，如果存在则添加计数器
            while output_path.exists():
                try:
                    output_path.unlink(missing_ok=True)
                    break
                except:
                    output_path = self._output_dir / f"{final_filename}_{counter}.pdf"
                    counter += 1
        else:
            # 根据配置生成文件名（不使用_masked后缀）
            base_name = self._generate_filename_from_config(pdf_path, pdf_info)
            sanitized_name = base_name
            output_path = self._output_dir / f"{base_name}.pdf"
            # 检查文件是否存在，如果存在则添加计数器
            while output_path.exists():
                try:
                    output_path.unlink(missing_ok=True)
                    break
                except:
                    output_path = self._output_dir / f"{base_name}_{counter}.pdf"
                    counter += 1
        
        self._logger.info(f"[TaskRunner] Processing PDF: {pdf_path.name}, total pages: {pdf.page_count}")
        self._logger.info(f"[TaskRunner] Number of rules: {len(self._rules)}")
        
        # 获取规则的页面范围（用于区域脱敏）
        all_pages_set = set(range(1, pdf.page_count + 1))
        
        # 对每个页面应用所有规则
        for page_idx in range(pdf.page_count):
            actual_page_num = page_idx + 1
            
            if not self._is_running:
                break
            
            self._logger.info(f"[TaskRunner] === Processing page {actual_page_num} ===")
            
            page = pdf.doc[page_idx]
            
            for rule in self._rules:
                rule_name = rule.get("rule_name", 'unknown')
                self._logger.info(f"[TaskRunner] Applying rule: {rule_name} to page {actual_page_num}")
                
                page_regions = rule.get("page_regions", {})
                use_prefix = rule.get("use_prefix_mask", False)
                use_regex = rule.get("use_regex_mask", False)
                
                # 获取有区域的页面集合（用于区域脱敏）
                pages_with_regions = set()
                for range_key in page_regions.keys():
                    pages = RuleCore._parse_page_range_key(range_key)
                    pages_with_regions.update(pages)
                
                self._logger.info(f"[TaskRunner] Rule {rule_name} has regions on pages: {pages_with_regions}")
                self._logger.info(f"[TaskRunner] Rule {rule_name} - use_prefix: {use_prefix}, use_regex: {use_regex}")
                
                # ===== 确定是否需要对此页面应用此规则 =====
                should_apply_rule = False
                
                # 检查文本脱敏是否需要应用（前缀或正则）
                if use_prefix or use_regex:
                    should_apply_rule = True
                
                # 检查区域脱敏是否需要应用
                if actual_page_num in pages_with_regions:
                    should_apply_rule = True
                
                if not should_apply_rule:
                    self._logger.info(f"[TaskRunner] Rule {rule_name} not applicable to page {actual_page_num}, skipping")
                    continue
                
                self._logger.info(f"[TaskRunner] Applying rule {rule_name} to page {actual_page_num}")
                
                ocr_texts = None
                if rule.get("use_ocr", False):
                    ocr_texts = self._ocr.recognize_page(page)
                    self._logger.info(f"[TaskRunner] OCR texts found: {len(ocr_texts) if ocr_texts else 0}")
                
                # 应用脱敏
                apply_mask_to_page(page, rule, rule.get("use_ocr", False), 
                                  ocr_texts, actual_page_num)
                
                # 获取当前页面的区域用于日志记录
                regions_for_log = []
                for range_key, region_list in page_regions.items():
                    pages = RuleCore._parse_page_range_key(range_key)
                    if actual_page_num in pages:
                        regions_for_log.extend(region_list)
                
                # 记录日志（只记录区域脱敏的操作）
                if regions_for_log:
                    log_mask_operation(self._logger, pdf_path.name, actual_page_num,
                                       regions_for_log, rule["rule_id"])
        
        # 尝试保存，如果失败则尝试使用不同的文件名
        max_retries = 5
        retry_count = 0
        saved = False
        while retry_count < max_retries and not saved:
            try:
                pdf.save(output_path)
                saved = True
            except Exception as save_error:
                self._logger.warning(f"Failed to save to {output_path}: {save_error}")
                if retry_count < max_retries - 1:
                    # 尝试使用不同的文件名
                    counter += 1
                    output_path = self._output_dir / f"{sanitized_name}_masked_{counter}.pdf"
                retry_count += 1
        
        if not saved:
            pdf.close()
            raise RuntimeError(f"Failed to save file after {max_retries} attempts")
        
        pdf.close()
        self._logger.info(f"Saved masked PDF to {output_path}")
        
        # 返回Excel记录（如果存在）
        return excel_record

    def stop(self):
        self._is_running = False
