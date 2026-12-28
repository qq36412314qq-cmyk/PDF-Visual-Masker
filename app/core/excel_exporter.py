import os
import json
import re
from pathlib import Path
from typing import List, Dict, Optional
import pandas as pd
from app.config.constants import OUTPUTS_DIR, RESOURCES_DIR
from app.utils.log_utils import setup_logger

logger = setup_logger()


class ExcelExporter:
    """
    Excel导出管理器 - 独立模块，用于导出文件处理记录
    """
    
    def __init__(self):
        self._enabled = False
        self._output_dir = OUTPUTS_DIR
        self._title_keywords = ["Income Tax Account", "Statement", "Invoice", "Notice of"]
        self._name_keywords = ["MR", "MRS", "MISS", "PTY LTD", "PTY. LTD.", "LIMITED"]
        self._date_keywords = ["Date of issue", "Issue date", "Statement date", "Date"]
        self._tfn_keywords = ["Tax file number", "TFN", "Tax File No"]
        self._our_ref_keywords = ["Our reference", "Our Ref", "Our Ref.", "Reference"]
        
        # 包含关键词的设置
        self._include_keyword_title = False
        self._include_keyword_name = False
        self._include_keyword_date = False
        self._include_keyword_tfn = False
        self._include_keyword_our_ref = False
        
        # 配置文件路径
        self._config_file = RESOURCES_DIR / "excel_config.json"
        self._ensure_directories()
        self._load_config()
    
    def _ensure_directories(self):
        """确保需要的目录存在"""
        self._output_dir.mkdir(parents=True, exist_ok=True)
        self._config_file.parent.mkdir(parents=True, exist_ok=True)
    
    def _load_config(self):
        """从配置文件加载设置"""
        if self._config_file.exists():
            try:
                with open(self._config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    self._enabled = config.get('enabled', False)
                    self._title_keywords = config.get('title_keywords', self._title_keywords)
                    self._name_keywords = config.get('name_keywords', self._name_keywords)
                    self._date_keywords = config.get('date_keywords', self._date_keywords)
                    self._tfn_keywords = config.get('tfn_keywords', self._tfn_keywords)
                    self._our_ref_keywords = config.get('our_ref_keywords', self._our_ref_keywords)
                    # 加载包含关键词的设置
                    self._include_keyword_title = config.get('include_keyword_title', False)
                    self._include_keyword_name = config.get('include_keyword_name', False)
                    self._include_keyword_date = config.get('include_keyword_date', False)
                    self._include_keyword_tfn = config.get('include_keyword_tfn', False)
                    self._include_keyword_our_ref = config.get('include_keyword_our_ref', False)
                    logger.info("Excel配置已加载")
            except Exception as e:
                logger.error(f"加载Excel配置失败: {e}")
    
    def _save_config(self):
        """保存设置到配置文件"""
        try:
            config = {
                'enabled': self._enabled,
                'title_keywords': self._title_keywords,
                'name_keywords': self._name_keywords,
                'date_keywords': self._date_keywords,
                'tfn_keywords': self._tfn_keywords,
                'our_ref_keywords': self._our_ref_keywords,
                # 保存包含关键词的设置
                'include_keyword_title': self._include_keyword_title,
                'include_keyword_name': self._include_keyword_name,
                'include_keyword_date': self._include_keyword_date,
                'include_keyword_tfn': self._include_keyword_tfn,
                'include_keyword_our_ref': self._include_keyword_our_ref
            }
            with open(self._config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
            logger.info("Excel配置已保存")
        except Exception as e:
            logger.error(f"保存Excel配置失败: {e}")
    
    def set_enabled(self, enabled: bool):
        """设置是否启用Excel导出"""
        self._enabled = enabled
        self._save_config()
        logger.info(f"Excel导出功能已{'启用' if enabled else '禁用'}")
    
    def is_enabled(self) -> bool:
        """检查是否启用Excel导出"""
        return self._enabled
    
    def set_output_dir(self, output_dir: Path):
        """设置输出目录"""
        self._output_dir = output_dir
        self._output_dir.mkdir(parents=True, exist_ok=True)
    
    def set_keywords(self, title_keywords: List[str], name_keywords: List[str], 
                    date_keywords: List[str], tfn_keywords: List[str], 
                    our_ref_keywords: List[str] = None,
                    include_keyword_title: bool = None,
                    include_keyword_name: bool = None,
                    include_keyword_date: bool = None,
                    include_keyword_tfn: bool = None,
                    include_keyword_our_ref: bool = None):
        """设置各列的关键词"""
        self._title_keywords = title_keywords if title_keywords else []
        self._name_keywords = name_keywords if name_keywords else []
        self._date_keywords = date_keywords if date_keywords else []
        self._tfn_keywords = tfn_keywords if tfn_keywords else []
        self._our_ref_keywords = our_ref_keywords if our_ref_keywords is not None else ["Our reference", "Our Ref", "Our Ref.", "Reference"]
        
        # 更新包含关键词的设置
        if include_keyword_title is not None:
            self._include_keyword_title = include_keyword_title
        if include_keyword_name is not None:
            self._include_keyword_name = include_keyword_name
        if include_keyword_date is not None:
            self._include_keyword_date = include_keyword_date
        if include_keyword_tfn is not None:
            self._include_keyword_tfn = include_keyword_tfn
        if include_keyword_our_ref is not None:
            self._include_keyword_our_ref = include_keyword_our_ref
            
        self._save_config()
        logger.debug(f"导出关键词已更新")
    
    def get_include_keyword_settings(self) -> Dict[str, bool]:
        """获取包含关键词的设置"""
        return {
            'title': self._include_keyword_title,
            'name': self._include_keyword_name,
            'date': self._include_keyword_date,
            'tfn': self._include_keyword_tfn,
            'our_ref': self._include_keyword_our_ref
        }
    
    def reset_to_default(self):
        """重置为默认值"""
        self._title_keywords = ["Income Tax Account", "Statement", "Invoice", "Notice of"]
        self._name_keywords = ["MR", "MRS", "MISS", "PTY LTD", "PTY. LTD.", "LIMITED"]
        self._date_keywords = ["Date of issue", "Issue date", "Statement date", "Date"]
        self._tfn_keywords = ["Tax file number", "TFN", "Tax File No"]
        self._our_ref_keywords = ["Our reference", "Our Ref", "Our Ref.", "Reference"]
        self._include_keyword_title = False
        self._include_keyword_name = False
        self._include_keyword_date = False
        self._include_keyword_tfn = False
        self._include_keyword_our_ref = False
        self._save_config()
        logger.info("Excel配置已重置为默认值")
    
    def get_keywords(self) -> Dict[str, List[str]]:
        """获取当前关键词配置"""
        return {
            "title_keywords": self._title_keywords,
            "name_keywords": self._name_keywords,
            "date_keywords": self._date_keywords,
            "tfn_keywords": self._tfn_keywords,
            "our_ref_keywords": self._our_ref_keywords
        }
    
    def extract_value(self, pdf_lines: List[str], keywords: List[str], include_keyword: bool = False) -> Optional[str]:
        """
        根据关键词从PDF文本行中提取值
        优先匹配更长的关键词
        include_keyword: 是否包含关键词本身
        """
        if not keywords or not pdf_lines:
            return None
        
        sorted_keywords = sorted(keywords, key=len, reverse=True)
        logger.debug(f"关键词列表（按长度排序）: {sorted_keywords}")
        
        # 尝试所有关键词，直到找到非空值
        for keyword in sorted_keywords:
            for idx, line in enumerate(pdf_lines):
                # 在原始行中查找关键词（使用正则表达式，不区分大小写）
                pattern = re.escape(keyword)
                match = re.search(pattern, line, re.IGNORECASE)
                if match:
                    keyword_start = match.start()
                    keyword_end = match.end()
                    
                    logger.debug(f"关键词='{keyword}' 匹配到行='{line}', 位置=[{keyword_start}, {keyword_end}]")
                    
                    if include_keyword:
                        # 勾选包含关键词：采集关键词同一行的完整内容
                        result = line.strip()
                        logger.debug(f"包含关键词模式，返回: '{result}'")
                        return result
                    else:
                        # 不勾选包含关键词：采集关键词同一行除关键词外后面的文本
                        remaining_text = line[keyword_end:].strip()
                        logger.debug(f"关键词后面原始文本: '{remaining_text}'")
                        
                        # 如果关键词后面只有分隔符或空，尝试提取实际值
                        if not remaining_text or remaining_text in [':', '：', '-', '--', '—']:
                            logger.debug("关键词后面为空或只有分隔符，尝试查找实际值")
                            
                            # 方法1: 在同一行查找冒号后的值
                            colon_pos = line.find(':', keyword_end)
                            if colon_pos != -1:
                                after_colon = line[colon_pos + 1:].strip()
                                if after_colon:
                                    logger.debug(f"在冒号后找到值: '{after_colon}'")
                                    return after_colon
                            
                            # 方法2: 在同一行查找等号后的值
                            eq_pos = line.find('=', keyword_end)
                            if eq_pos != -1:
                                after_eq = line[eq_pos + 1:].strip()
                                if after_eq:
                                    logger.debug(f"在等号后找到值: '{after_eq}'")
                                    return after_eq
                            
                            # 方法3: 尝试取下一行（如果存在）
                            if idx + 1 < len(pdf_lines):
                                next_line = pdf_lines[idx + 1].strip()
                                if next_line:
                                    logger.debug(f"取下一行作为值: '{next_line}'")
                                    return next_line
                            
                            # 这个关键词没找到值，继续尝试下一个关键词
                            logger.debug(f"关键词='{keyword}' 未找到值，继续尝试下一个关键词")
                            continue
                        else:
                            # 直接返回关键词后面的内容
                            logger.debug(f"最终提取结果: '{remaining_text}'")
                            return remaining_text
        
        # 所有关键词都尝试过了，没有找到
        logger.debug("所有关键词都尝试过，未找到值")
        return None
    
    def extract_tfn_value(self, pdf_lines: List[str]) -> Optional[str]:
        """
        提取TFN号码 - 特殊处理，提取数字部分
        """
        if not self._tfn_keywords or not pdf_lines:
            return None
        
        sorted_keywords = sorted(self._tfn_keywords, key=len, reverse=True)
        logger.debug(f"TFN关键词列表（按长度排序）: {sorted_keywords}")
        
        # 尝试所有关键词，直到找到非空值
        for keyword in sorted_keywords:
            for line in pdf_lines:
                # 使用正则表达式查找关键词（不区分大小写）
                pattern = re.escape(keyword)
                match = re.search(pattern, line, re.IGNORECASE)
                if match:
                    keyword_start = match.start()
                    keyword_end = match.end()
                    
                    logger.debug(f"TFN关键词='{keyword}' 匹配到行: '{line}', 位置: [{keyword_start}, {keyword_end}]")
                    
                    # 先尝试在同一行提取数字
                    numbers = re.findall(r'\d+', line)
                    logger.debug(f"在TFN行中找到的数字: {numbers}")
                    
                    if numbers:
                        # 优先找9位数字（标准TFN格式）
                        for num in numbers:
                            if len(num) == 9:
                                logger.debug(f"找到标准9位TFN: {num}")
                                return num
                        # 如果没有9位，返回最长的数字
                        longest_num = max(numbers, key=len)
                        logger.debug(f"找到数字: {longest_num}")
                        return longest_num
                    
                    # 如果同一行没有数字，尝试在关键词后面找内容
                    remaining_text = line[keyword_end:].strip()
                    logger.debug(f"关键词后面的内容: '{remaining_text}'")
                    
                    if remaining_text:
                        # 去除冒号等分隔符
                        if remaining_text[0] in [':', '：']:
                            remaining_text = remaining_text[1:].strip()
                        
                        if remaining_text:
                            logger.debug(f"提取的TFN内容: '{remaining_text}'")
                            return remaining_text
                        else:
                            # 这个关键词没找到值，继续尝试下一个关键词
                            logger.debug(f"关键词='{keyword}' 未找到值，继续尝试下一个关键词")
                            continue
                    else:
                        # 这个关键词没找到值，继续尝试下一个关键词
                        logger.debug(f"关键词='{keyword}' 未找到值，继续尝试下一个关键词")
                        continue
        
        # 所有关键词都尝试过了，没有找到
        logger.debug("所有TFN关键词都尝试过，未找到值")
        return None
    
    def export_to_excel(self, records: List[Dict]) -> Optional[str]:
        """
        导出记录到Excel文件（累加操作，使用固定文件名）
        :param records: 记录列表，每个记录包含: pdf_path, title, name, date, tfn, our_ref
        :return: 生成的Excel文件路径，如果未启用则返回None
        """
        if not self._enabled:
            logger.info("Excel导出功能未启用，跳过导出")
            return None
        
        if not records:
            logger.warning("没有可导出的记录")
            return None
        
        try:
            # 使用固定文件名
            excel_path = self._output_dir / "processing_records.xlsx"
            self._output_dir.mkdir(parents=True, exist_ok=True)
            
            # 如果文件已存在，读取现有数据
            existing_data = []
            if excel_path.exists():
                try:
                    df_existing = pd.read_excel(excel_path)
                    existing_data = df_existing.to_dict('records')
                    logger.info(f"读取现有Excel文件，包含 {len(existing_data)} 条记录")
                except Exception as e:
                    logger.warning(f"读取现有Excel文件失败，将创建新文件: {e}")
            
            # 合并现有数据和新数据
            all_records = existing_data + records
            
            # 先保存到临时文件，然后尝试替换原文件（防止文件被占用）
            import tempfile
            import shutil
            
            # 创建临时文件
            temp_file = tempfile.NamedTemporaryFile(
                suffix='.xlsx', 
                dir=self._output_dir, 
                delete=False
            )
            temp_file.close()
            temp_path = Path(temp_file.name)
            
            try:
                # 先写入临时文件
                df = pd.DataFrame(all_records)
                df.to_excel(temp_path, index=False, columns=['Title', 'Name', 'Date', 'TFN', 'Our Reference', 'Processing Time'])
                
                logger.debug(f"临时文件已写入: {temp_path}")
                
                # 尝试替换原文件
                try:
                    if excel_path.exists():
                        # 尝试先删除原文件
                        try:
                            os.remove(excel_path)
                            logger.debug("原Excel文件已删除")
                        except PermissionError:
                            logger.warning(f"原Excel文件被占用，无法删除。将使用备用文件名")
                            # 使用备用文件名
                            from datetime import datetime
                            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                            excel_path = self._output_dir / f"processing_records_{timestamp}.xlsx"
                    
                    # 重命名临时文件到目标文件
                    shutil.move(str(temp_path), str(excel_path))
                    
                    logger.info(f"Excel文件已更新，新增 {len(records)} 条记录，总共 {len(all_records)} 条记录: {excel_path}")
                    logger.debug(f"新增记录详情: {records}")
                    return str(excel_path)
                    
                except Exception as e:
                    logger.warning(f"无法替换原文件，临时文件已保存: {temp_path}. 错误: {e}")
                    return str(temp_path)
                    
            finally:
                # 清理临时文件（如果还存在）
                if temp_path.exists():
                    try:
                        temp_path.unlink()
                    except:
                        pass
            
        except Exception as e:
            logger.error(f"导出Excel失败: {e}", exc_info=True)
            return None


excel_exporter = ExcelExporter()
