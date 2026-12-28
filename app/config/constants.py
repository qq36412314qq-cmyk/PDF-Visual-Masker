from pathlib import Path

BASE_DIR = Path(__file__).parent.parent.parent.resolve()

RESOURCES_DIR = BASE_DIR / "resources"
RULES_DIR = RESOURCES_DIR / "rules"
TEMP_DIR = RESOURCES_DIR / "temp"
OUTPUTS_DIR = RESOURCES_DIR / "outputs"
LOGS_DIR = RESOURCES_DIR / "logs"

MASK_TYPES = {
    "block": "Black Block",
    "blur": "Gaussian Blur",
    "mosaic": "Mosaic",
    "prefix": "Keyword Prefix",
    "regex": "Regular Expression"
}

DEFAULT_MASK_TYPE = "block"

PDF_SUFFIXES = {".pdf"}

DEFAULT_BATCH_THREADS = 4
MAX_BATCH_THREADS = 8

DEFAULT_MOSAIC_SIZE = 15
DEFAULT_BLUR_STRENGTH = 5

LANGUAGES = {
    "zh_CN": "中文",
    "en_US": "English"
}
DEFAULT_LANGUAGE = "zh_CN"
