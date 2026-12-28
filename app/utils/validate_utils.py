from pathlib import Path
from typing import Dict, Tuple, Optional
import fitz


def validate_pdf(file_path: Path) -> Tuple[bool, Optional[str]]:
    try:
        if not file_path.exists():
            return False, "File does not exist"
        doc = fitz.open(str(file_path))
        if doc.is_encrypted:
            doc.close()
            return False, "PDF is encrypted"
        if doc.page_count == 0:
            doc.close()
            return False, "PDF is empty"
        doc.close()
        return True, None
    except Exception as e:
        return False, f"Invalid PDF: {str(e)}"


def validate_rule(rule: Dict) -> Tuple[bool, Optional[str]]:
    required_fields = ["rule_id", "rule_name", "mask_type"]
    for field in required_fields:
        if field not in rule:
            return False, f"Missing required field: {field}"
    return True, None


def validate_coordinates(x1: float, y1: float, x2: float, y2: float,
                         page_width: float, page_height: float) -> Tuple[float, float, float, float]:
    x1 = max(0, min(x1, page_width))
    y1 = max(0, min(y1, page_height))
    x2 = max(0, min(x2, page_width))
    y2 = max(0, min(y2, page_height))
    if x1 > x2:
        x1, x2 = x2, x1
    if y1 > y2:
        y1, y2 = y2, y1
    return x1, y1, x2, y2
