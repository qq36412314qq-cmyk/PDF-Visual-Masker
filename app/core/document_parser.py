import fitz
import re
import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import logging
from app.config.constants import RESOURCES_DIR

logger = logging.getLogger("pdf_masker")


class DocumentParser:
    """PDF文档解析器，用于提取文档标题和主体信息"""
    
    # 关键词库配置文件路径
    KEYWORDS_CONFIG_FILE = RESOURCES_DIR / "keywords_config.json"
    
    def __init__(self):
        # 默认标题关键词库
        self.default_title_keywords = [
            "INVOICE", "INVOICE NO", "INVOICE NUMBER",
            "TAX INVOICE", "BILL", "BILL OF SALE",
            "STATEMENT", "RECEIPT",
            "PURCHASE ORDER", "ORDER",
            "DELIVERY NOTE", "DELIVERY DOCKET",
            "QUOTE", "QUOTATION",
            "INVOICE DATE", "DATE ISSUED",
            "INVOICE", "INVOICE NO", "INVOICE NO.", "INVOICE #",
            "REFERENCE", "REF NO", "REF",
            "CUSTOMER INVOICE", "CUSTOMER STATEMENT",
            "PAYMENT ADVICE", "PAYMENT",
            "ACCOUNT", "ACCOUNT STATEMENT",
            "DOCUMENT", "DOCUMENT NO", "DOCUMENT NO.",
            "DOCUMENT #", "DOCUMENT ID",
            "DOCUMENT TYPE", "DOCUMENT TYPE:"
        ]
        
        # 默认主体关键词库（用于匹配用户名/主体）
        self.default_subject_keywords = [
            "PTY LTD", "PTY. LTD.", "PTY LTD", "PTY LTD",
            "PTY LIMITED", "LIMITED", "LTD", "LTD.",
            "MR ", "MR. ", "MRS ", "MRS. ",
            "MS ", "MS. ", "MISS ", "MISS.",
            "DR ", "DR. ", "PROF ", "PROF.",
            "COMPANY", "CORPORATION", "CORP", "CORP.",
            "INCORPORATED", "INC", "INC.",
            "TRADING AS", "T/A", "T/A ",
            "AND SONS", "BROTHERS",
            "PARTNERSHIP", "PARTNERS",
            "HOLDINGS", "GROUP",
            "ENTERPRISES", "ENTERPRISE",
            "BUSINESS", "SERVICES",
            "SOLICITORS", "LAWYERS",
            "ATTORNEYS", "ACCOUNTANTS",
            "DOCTORS", "CLINIC",
            "HOSPITAL", "MEDICAL",
            "SCHOOL", "COLLEGE", "UNIVERSITY",
            "ASSOCIATION", "ASSOCIATED",
            "COOPERATIVE", "CO-OP",
            "TRUST", "FOUNDATION",
            "INSTITUTE", "INSTITUTION",
            "AUTHORITY", "BOARD",
            "COUNCIL", "COMMITTEE",
            "SOCIETY", "CLUB",
            "ASSOCIATION", "GUILD",
            "LEAGUE", "UNION",
            "FEDERATION", "CONGRESS",
            "CHURCH", "TEMPLE", "MOSQUE", "SYNAGOGUE",
            "GOVERNMENT", "STATE", "CITY", "TOWN", "COUNCIL",
            "AUTHORITY", "DEPARTMENT", "MINISTRY",
            "BUREAU", "AGENCY",
            "COMMISSION", "BOARD",
            "CORPORATION", "BOARD",
            "AUTHORITY",
            "COUNCIL", "AUTHORITY",
            "COMMISSION", "BOARD",
            "CORPORATION",
            "GOVERNMENT",
            "STATE", "CITY", "TOWN",
            "DEPARTMENT", "MINISTRY",
            "BUREAU", "AGENCY"
        ]
        
        # 默认时间关键词库
        self.default_date_keywords = [
            "DATE", "DATE:", "DATE OF", "DATE ISSUED", "ISSUED ON",
            "INVOICE DATE", "BILL DATE", "STATEMENT DATE",
            "DATED", "DATED:",
            "PERIOD ENDING", "PERIOD START",
            "YEAR ENDED", "FINANCIAL YEAR",
            "日期", "發票日期", "單據日期"
        ]
        
        # 默认PO BOX相关模式
        self.default_pobox_patterns = [
            r"PO\s+BOX",
            r"P\.O\.\s+BOX",
            r"POST\s+BOX",
            r"POST\s+OFFICE\s+BOX",
            r"PO\s+BOX\s+\d+",
            r"P\.O\.\s+BOX\s+\d+"
        ]
        
        # 初始化当前关键词库
        self.title_keywords = []
        self.subject_keywords = []
        self.date_keywords = []
        self.pobox_patterns = []
        
        # 尝试从配置文件加载
        self._load_from_config()
    
    def set_title_keywords(self, keywords: List[str]):
        """设置自定义标题关键词库"""
        self.title_keywords = keywords
        self._save_to_config()
    
    def set_subject_keywords(self, keywords: List[str]):
        """设置自定义主体关键词库"""
        self.subject_keywords = keywords
        self._save_to_config()
    
    def set_date_keywords(self, keywords: List[str]):
        """设置自定义日期关键词库"""
        self.date_keywords = keywords
        self._save_to_config()
    
    def add_title_keyword(self, keyword: str):
        """添加标题关键词"""
        if keyword.strip() and keyword.strip() not in self.title_keywords:
            self.title_keywords.append(keyword.strip())
            self._save_to_config()
    
    def add_subject_keyword(self, keyword: str):
        """添加主体关键词"""
        if keyword.strip() and keyword.strip() not in self.subject_keywords:
            self.subject_keywords.append(keyword.strip())
            self._save_to_config()
    
    def add_date_keyword(self, keyword: str):
        """添加日期关键词"""
        if keyword.strip() and keyword.strip() not in self.date_keywords:
            self.date_keywords.append(keyword.strip())
            self._save_to_config()
    
    def _load_from_config(self):
        """从配置文件加载关键词库"""
        try:
            if self.KEYWORDS_CONFIG_FILE.exists():
                with open(self.KEYWORDS_CONFIG_FILE, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                self.title_keywords = data.get("title_keywords", self.default_title_keywords)
                self.subject_keywords = data.get("subject_keywords", self.default_subject_keywords)
                self.date_keywords = data.get("date_keywords", self.default_date_keywords)
                self.pobox_patterns = data.get("pobox_patterns", self.default_pobox_patterns)
                logger.info(f"已从配置文件加载关键词库: {self.KEYWORDS_CONFIG_FILE}")
            else:
                # 使用默认值
                self.title_keywords = self.default_title_keywords.copy()
                self.subject_keywords = self.default_subject_keywords.copy()
                self.date_keywords = self.default_date_keywords.copy()
                self.pobox_patterns = self.default_pobox_patterns.copy()
                self._save_to_config()
                logger.info("使用默认关键词库并创建配置文件")
        except Exception as e:
            logger.error(f"加载关键词库配置失败: {e}")
            # 出错时使用默认值
            self.title_keywords = self.default_title_keywords.copy()
            self.subject_keywords = self.default_subject_keywords.copy()
            self.date_keywords = self.default_date_keywords.copy()
            self.pobox_patterns = self.default_pobox_patterns.copy()
    
    def _save_to_config(self):
        """保存关键词库到配置文件"""
        try:
            # 确保目录存在
            self.KEYWORDS_CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
            
            keywords_data = {
                "title_keywords": self.title_keywords,
                "subject_keywords": self.subject_keywords,
                "date_keywords": self.date_keywords,
                "pobox_patterns": self.pobox_patterns
            }
            
            with open(self.KEYWORDS_CONFIG_FILE, 'w', encoding='utf-8') as f:
                json.dump(keywords_data, f, ensure_ascii=False, indent=2)
            
            logger.debug(f"关键词库已保存到配置文件: {self.KEYWORDS_CONFIG_FILE}")
        except Exception as e:
            logger.error(f"保存关键词库配置失败: {e}")
    
    def reset_to_default(self):
        """重置为默认关键词库"""
        self.title_keywords = self.default_title_keywords.copy()
        self.subject_keywords = self.default_subject_keywords.copy()
        self.date_keywords = self.default_date_keywords.copy()
        self.pobox_patterns = self.default_pobox_patterns.copy()
        self._save_to_config()
        logger.info("关键词库已重置为默认值")
    
    def extract_first_page_text(self, pdf_path: Path) -> Optional[List[str]]:
        """提取PDF第一页文本并按行拆分"""
        try:
            doc = fitz.open(str(pdf_path))
            if doc.page_count < 1:
                logger.error(f"PDF文件为空: {pdf_path}")
                return None
            
            page = doc[0]
            text = page.get_text("text")
            doc.close()
            
            # 按行拆分文本，过滤空行
            lines = [line.strip() for line in text.split('\n') if line.strip()]
            return lines
        except Exception as e:
            logger.error(f"提取PDF文本失败: {e}")
            return None
    
    def find_pobox_line(self, lines: List[str]) -> Optional[Tuple[int, str]]:
        """查找包含PO BOX的行"""
        for idx, line in enumerate(lines):
            for pattern in self.pobox_patterns:
                if re.search(pattern, line, re.IGNORECASE):
                    return (idx, line)
        return None
    
    def find_subject_by_pobox(self, lines: List[str]) -> Optional[str]:
        """通过PO BOX查找主体"""
        pobox_info = self.find_pobox_line(lines)
        if pobox_info:
            idx, _ = pobox_info
            if idx > 0:
                subject_line = lines[idx - 1].strip()
                # 检查上一行是否为空
                if not subject_line and idx > 1:
                    subject_line = lines[idx - 2].strip()
                if subject_line:
                        return subject_line
        return None
    
    def find_subject_by_keywords(self, lines: List[str]) -> Optional[str]:
        """通过主体关键词查找"""
        for line in lines:
            for keyword in self.subject_keywords:
                if keyword in line.upper():
                    return line.strip()
        return None
    
    def extract_subject(self, lines: List[str]) -> Optional[str]:
        """提取主体信息"""
        # 首先尝试PO BOX方法
        subject = self.find_subject_by_pobox(lines)
        if subject:
            return subject
        
        # 然后尝试关键词方法
        subject = self.find_subject_by_keywords(lines)
        return subject
    
    def extract_title(self, lines: List[str]) -> Optional[str]:
        """从第一页上半部分提取标题"""
        # 只考虑第一页上半部分（前20行）
        top_lines = lines[:20] if len(lines) > 20 else lines
        
        for line in top_lines:
            line_upper = line.upper()
            for keyword in self.title_keywords:
                if keyword in line_upper:
                    return line.strip()
        
        # 如果没有匹配到关键词，返回第一行（如果非空）
        if top_lines:
            return top_lines[0].strip()
        return None
    
    def extract_date(self, lines: List[str]) -> Optional[str]:
        """从第一页上半部分提取日期"""
        # 只考虑第一页上半部分（前20行）
        top_lines = lines[:20] if len(lines) > 20 else lines
        
        for line in top_lines:
            line_upper = line.upper()
            for keyword in self.date_keywords:
                if keyword in line_upper:
                    return line.strip()
        
        return None
    
    def parse_document(self, pdf_path: Path) -> Dict:
        """解析PDF文档，返回标题、主体和日期信息"""
        result = {
            "success": False,
            "title": None,
            "subject": None,
            "date": None,
            "pdf_path": str(pdf_path) if pdf_path else None,
            "error": None
        }
        
        try:
            lines = self.extract_first_page_text(pdf_path)
            if not lines:
                result["error"] = "无法提取PDF文本"
                return result
            
            title = self.extract_title(lines)
            subject = self.extract_subject(lines)
            date = self.extract_date(lines)
            
            result["title"] = title
            result["subject"] = subject
            result["date"] = date
            result["success"] = True
            
            logger.info(f"文档解析完成: 标题={title}, 主体={subject}, 日期={date}")
            
        except Exception as e:
            result["error"] = str(e)
            logger.error(f"文档解析失败: {e}")
        
        return result
    
    def extract_info_from_pdf(self, pdf_path: Path) -> Dict[str, Optional[str]]:
        """从PDF文件中提取标题、主体和日期信息"""
        info = {
            "title": None,
            "subject": None,
            "date": None
        }
        
        try:
            lines = self.extract_first_page_text(pdf_path)
            if not lines:
                return info
            
            # 只考虑第一页上半部分（前20行）
            top_lines = lines[:20] if len(lines) > 20 else lines
            
            # 查找标题匹配
            title_keywords_sorted = sorted(self.title_keywords, key=len, reverse=True)
            for line in top_lines:
                line_upper = line.upper()
                for keyword in title_keywords_sorted:
                    if keyword.upper() in line_upper:
                        info["title"] = line.strip()
                        break
                if info["title"]:
                    break
            
            # 查找主体匹配
            subject_keywords_sorted = sorted(self.subject_keywords, key=len, reverse=True)
            for line in top_lines:
                line_upper = line.upper()
                for keyword in subject_keywords_sorted:
                    if keyword.upper() in line_upper:
                        info["subject"] = line.strip()
                        break
                if info["subject"]:
                    break
            
            # 查找日期匹配
            date_keywords_sorted = sorted(self.date_keywords, key=len, reverse=True)
            for line in top_lines:
                line_upper = line.upper()
                for keyword in date_keywords_sorted:
                    if keyword.upper() in line_upper:
                        info["date"] = line.strip()
                        break
                if info["date"]:
                    break
            
            logger.debug(f"从PDF提取信息: {info}")
            
        except Exception as e:
            logger.error(f"从PDF提取信息失败: {e}")
        
        return info
    
    def extract_filename_from_pdf(self, pdf_path: Path) -> Optional[str]:
        """
        从PDF文件中提取文件名
        规则：
        1. 只查询PDF第一页的上半部分
        2. 匹配标题库关键词，找到则取整行作为标题
        3. 匹配主体关键词，找到则取整行作为主体
        4. 如果都找到，则文件名 = 标题+主体
        5. 如果只找到一个，则使用找到的那个
        6. 如果都没找到，返回None（使用默认逻辑）
        """
        try:
            lines = self.extract_first_page_text(pdf_path)
            if not lines:
                return None
            
            # 只考虑第一页上半部分（前20行）
            top_lines = lines[:20] if len(lines) > 20 else lines
            logger.debug(f"PDF第一页前20行: {top_lines}")
            
            title_line = None
            subject_line = None
            
            # 查找标题匹配（不区分大小写，优先匹配更长的关键词）
            title_keywords_sorted = sorted(self.title_keywords, key=len, reverse=True)
            for line in top_lines:
                line_upper = line.upper()
                for keyword in title_keywords_sorted:
                    keyword_upper = keyword.upper()
                    if keyword_upper in line_upper:
                        title_line = line.strip()
                        logger.debug(f"找到标题匹配: '{title_line}', 关键词: '{keyword}'")
                        break
                if title_line:
                    break
            
            # 查找主体匹配（不区分大小写，优先匹配更长的关键词）
            subject_keywords_sorted = sorted(self.subject_keywords, key=len, reverse=True)
            for line in top_lines:
                line_upper = line.upper()
                for keyword in subject_keywords_sorted:
                    if keyword.upper() in line_upper:
                        subject_line = line.strip()
                        logger.debug(f"找到主体匹配: {subject_line}, 关键词: {keyword}")
                        break
                if subject_line:
                    break
            
            # 构建文件名
            if title_line and subject_line:
                filename = f"{title_line}-{subject_line}"
                logger.info(f"文件名匹配成功 (标题-主体): {filename}")
                return filename
            elif title_line:
                filename = f"{title_line}-Name"
                logger.info(f"文件名匹配成功 (仅标题): {filename}")
                return filename
            elif subject_line:
                filename = f"Title-{subject_line}"
                logger.info(f"文件名匹配成功 (仅主体): {filename}")
                return filename
            else:
                logger.info(f"未找到匹配的标题或主体关键词")
                return None
                
        except Exception as e:
            logger.error(f"从PDF提取文件名失败: {e}")
            return None
    
    def get_keywords_json(self) -> str:
        """获取当前关键词库为JSON格式"""
        keywords_data = {
            "title_keywords": self.title_keywords,
            "subject_keywords": self.subject_keywords,
            "date_keywords": self.date_keywords,
            "pobox_patterns": self.pobox_patterns
        }
        return json.dumps(keywords_data, ensure_ascii=False, indent=2)
    
    def load_keywords_from_json(self, json_str: str):
        """从JSON加载关键词库"""
        try:
            data = json.loads(json_str)
            if "title_keywords" in data:
                self.title_keywords = data["title_keywords"]
            if "subject_keywords" in data:
                self.subject_keywords = data["subject_keywords"]
            if "date_keywords" in data:
                self.date_keywords = data["date_keywords"]
            if "pobox_patterns" in data:
                self.pobox_patterns = data["pobox_patterns"]
        except Exception as e:
            logger.error(f"加载关键词库失败: {e}")
    
    def save_keywords_to_file(self, file_path: Path):
        """保存关键词库到文件"""
        try:
            keywords_data = {
                "title_keywords": self.title_keywords,
                "subject_keywords": self.subject_keywords,
                "date_keywords": self.date_keywords,
                "pobox_patterns": self.pobox_patterns
            }
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(keywords_data, f, ensure_ascii=False, indent=2)
            logger.info(f"关键词库已保存到: {file_path}")
        except Exception as e:
            logger.error(f"保存关键词库失败: {e}")
    
    def load_keywords_from_file(self, file_path: Path):
        """从文件加载关键词库"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            if "title_keywords" in data:
                self.title_keywords = data["title_keywords"]
            if "subject_keywords" in data:
                self.subject_keywords = data["subject_keywords"]
            if "date_keywords" in data:
                self.date_keywords = data["date_keywords"]
            if "pobox_patterns" in data:
                self.pobox_patterns = data["pobox_patterns"]
            logger.info(f"关键词库已从文件加载: {file_path}")
        except Exception as e:
            logger.error(f"加载关键词库文件失败: {e}")


# 全局解析器实例
document_parser = DocumentParser()
