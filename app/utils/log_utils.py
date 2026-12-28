import logging
from pathlib import Path
from datetime import datetime
from typing import Optional
from app.config.constants import LOGS_DIR


def setup_logger(name: str = "pdf_masker", log_file: Optional[Path] = None) -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)
    logger.handlers.clear()

    if log_file is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = LOGS_DIR / f"masker_{timestamp}.log"

    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setLevel(logging.DEBUG)
    file_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    file_handler.setFormatter(file_formatter)

    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_formatter = logging.Formatter(
        '%(levelname)s: %(message)s'
    )
    console_handler.setFormatter(console_formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger


def log_mask_operation(logger: logging.Logger, filename: str, page_num: int,
                       regions: list, rule_id: str, success: bool = True):
    status = "SUCCESS" if success else "FAILED"
    logger.info(
        f"[{status}] File: {filename}, Page: {page_num}, Regions: {len(regions)}, RuleID: {rule_id}"
    )
