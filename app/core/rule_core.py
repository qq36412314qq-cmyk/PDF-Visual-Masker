from pathlib import Path
from typing import Dict, List, Optional, Tuple
import json
from datetime import datetime
from app.config.constants import RULES_DIR, DEFAULT_MASK_TYPE
from app.utils.validate_utils import validate_rule


class RuleCore:
    def __init__(self):
        self.rules: List[Dict] = []

    @staticmethod
    def generate_rule_id() -> str:
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        return f"R{timestamp}"

    def create_rule(self, rule_name: str, mask_type: str = DEFAULT_MASK_TYPE,
                    page_num: int = 1, regions: List[Dict] = None, **kwargs) -> Dict:
        rule_id = self.generate_rule_id()
        regions = regions if regions else []
        rule = {
            "rule_id": rule_id,
            "rule_name": rule_name,
            "mask_type": mask_type,
            "mosaic_size": 15,
            "blur_strength": 5,
            "use_ocr": False,
            # 支持多前缀（列表格式）
            "match_prefixes": kwargs.get("match_prefixes", []),
            "mask_length": kwargs.get("mask_length", 0),
            # 支持多正则（列表格式）
            "regex_patterns": kwargs.get("regex_patterns", []),
            "page_regions": {
                str(page_num): regions
            },
            # 保留旧字段兼容性
            "match_prefix": kwargs.get("match_prefix", ""),
            "regex_pattern": kwargs.get("regex_pattern", ""),
            **kwargs
        }
        self.rules.append(rule)
        return rule

    def update_rule(self, rule_id: str, **kwargs) -> bool:
        for i, rule in enumerate(self.rules):
            if rule["rule_id"] == rule_id:
                self.rules[i].update(kwargs)
                return True
        return False

    def delete_rule(self, rule_id: str) -> bool:
        for i, rule in enumerate(self.rules):
            if rule["rule_id"] == rule_id:
                self.rules.pop(i)
                return True
        return False

    def get_rule(self, rule_id: str) -> Optional[Dict]:
        for rule in self.rules:
            if rule["rule_id"] == rule_id:
                return rule
        return None

    def add_regions_to_rule(self, rule_id: str, page_num: int, regions: List[Dict]) -> bool:
        for rule in self.rules:
            if rule["rule_id"] == rule_id:
                key = str(page_num)
                if key not in rule["page_regions"]:
                    rule["page_regions"][key] = []
                rule["page_regions"][key].extend(regions)
                return True
        return False

    def get_regions_for_page(self, rule_id: str, page_num: int) -> List[Dict]:
        rule = self.get_rule(rule_id)
        if not rule:
            return []
        
        page_regions = []
        for range_key, regions in rule["page_regions"].items():
            pages = self._parse_page_range_key(range_key)
            if page_num in pages:
                page_regions.extend(regions)
        
        return page_regions

    @staticmethod
    def _parse_page_range_key(range_key: str) -> List[int]:
        result = []
        range_key = str(range_key).strip()
        if '-' in range_key:
            try:
                parts = range_key.split('-')
                if len(parts) == 2:
                    start = int(parts[0].strip())
                    end = int(parts[1].strip())
                    result.extend(range(start, end + 1))
            except Exception as e:
                import logging
                logger = logging.getLogger("pdf_masker")
                logger.warning(f"[RuleCore] Failed to parse page range '{range_key}': {e}")
                pass
        else:
            try:
                page = int(range_key)
                result.append(page)
            except Exception as e:
                import logging
                logger = logging.getLogger("pdf_masker")
                logger.warning(f"[RuleCore] Failed to parse page number '{range_key}': {e}")
                pass
        return result

    def import_rule(self, file_path: Path) -> Tuple[bool, Optional[str]]:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                rule = json.load(f)
            # 迁移旧格式到多前缀/多正则格式
            self._migrate_rule_format(rule)
            is_valid, error = validate_rule(rule)
            if not is_valid:
                return False, error
            self.rules.append(rule)
            return True, None
        except Exception as e:
            return False, str(e)

    def _migrate_rule_format(self, rule: Dict):
        """迁移旧格式规则到新格式"""
        # 迁移单前缀到多前缀
        if "match_prefix" in rule and rule["match_prefix"]:
            if "match_prefixes" not in rule:
                rule["match_prefixes"] = []
            if rule["match_prefix"] not in rule["match_prefixes"]:
                rule["match_prefixes"].append(rule["match_prefix"])
        
        # 迁移单正则到多正则
        if "regex_pattern" in rule and rule["regex_pattern"]:
            if "regex_patterns" not in rule:
                rule["regex_patterns"] = []
            if rule["regex_pattern"] not in rule["regex_patterns"]:
                rule["regex_patterns"].append(rule["regex_pattern"])

    def export_rule(self, rule_id: str, file_path: Path) -> Tuple[bool, Optional[str]]:
        rule = self.get_rule(rule_id)
        if not rule:
            return False, "Rule not found"
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(rule, f, ensure_ascii=False, indent=2)
            return True, None
        except Exception as e:
            return False, str(e)

    def load_rules_from_dir(self, dir_path: Optional[Path] = None):
        if dir_path is None:
            dir_path = RULES_DIR
        if not dir_path.exists():
            return
        for file_path in dir_path.glob("*.maskrule"):
            self.import_rule(file_path)

    @staticmethod
    def parse_page_range(page_range: str, total_pages: int) -> List[int]:
        pages = []
        if not page_range.strip():
            return list(range(total_pages))
        parts = page_range.split(',')
        for part in parts:
            part = part.strip()
            if '-' in part:
                try:
                    start, end = part.split('-')
                    start = max(0, int(start) - 1)
                    end = min(total_pages - 1, int(end) - 1)
                    pages.extend(range(start, end + 1))
                except:
                    pass
            else:
                try:
                    page_num = max(0, min(total_pages - 1, int(part) - 1))
                    pages.append(page_num)
                except:
                    pass
        return sorted(list(set(pages)))

    def get_rule_prefixes(self, rule: Dict) -> List[str]:
        """获取规则的所有前缀（支持新旧格式）"""
        prefixes = []
        # 新格式：多前缀列表
        if "match_prefixes" in rule and rule["match_prefixes"]:
            prefixes.extend(rule["match_prefixes"])
        # 旧格式：单前缀
        elif "match_prefix" in rule and rule["match_prefix"]:
            prefixes.append(rule["match_prefix"])
        return [p for p in prefixes if p.strip()]

    def get_rule_regex_patterns(self, rule: Dict) -> List[str]:
        """获取规则的所有正则表达式（支持新旧格式）"""
        patterns = []
        # 新格式：多正则列表
        if "regex_patterns" in rule and rule["regex_patterns"]:
            patterns.extend(rule["regex_patterns"])
        # 旧格式：单正则
        elif "regex_pattern" in rule and rule["regex_pattern"]:
            patterns.append(rule["regex_pattern"])
        return [p for p in patterns if p.strip()]
    
    def save_rules(self, file_path: Optional[Path] = None) -> Tuple[bool, Optional[str]]:
        """保存所有规则到文件"""
        if file_path is None:
            file_path = RULES_DIR / "saved_rules.json"
        try:
            # 确保目录存在
            file_path.parent.mkdir(parents=True, exist_ok=True)
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(self.rules, f, ensure_ascii=False, indent=2)
            return True, None
        except Exception as e:
            return False, str(e)
    
    def load_rules_from_file(self, file_path: Optional[Path] = None) -> Tuple[bool, Optional[str]]:
        """从文件加载规则"""
        if file_path is None:
            file_path = RULES_DIR / "saved_rules.json"
        if not file_path.exists():
            return True, None  # 文件不存在不算错误
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                rules = json.load(f)
            if not isinstance(rules, list):
                return False, "Invalid rules file format"
            # 迁移和验证每个规则
            for rule in rules:
                self._migrate_rule_format(rule)
                is_valid, error = validate_rule(rule)
                if is_valid:
                    # 检查是否已存在相同ID的规则
                    existing = self.get_rule(rule.get("rule_id", ""))
                    if not existing:
                        self.rules.append(rule)
            return True, None
        except Exception as e:
            return False, str(e)
