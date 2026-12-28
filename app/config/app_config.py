from pathlib import Path
import json
import logging
from .constants import (
    RULES_DIR, TEMP_DIR, OUTPUTS_DIR, LOGS_DIR,
    DEFAULT_LANGUAGE, DEFAULT_BATCH_THREADS
)

logger = logging.getLogger(__name__)


class AppConfig:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self.language = DEFAULT_LANGUAGE
        self.batch_threads = DEFAULT_BATCH_THREADS
        self.output_dir = OUTPUTS_DIR
        self.rule_dir = RULES_DIR
        self.temp_dir = TEMP_DIR
        self.log_dir = LOGS_DIR
        self.filename_config = {
            "use_original_filename": True,
            "use_title": False,
            "use_subject": False,
            "use_date": False
        }
        
        # 记忆上次浏览的目录
        self.last_pdf_dir = Path.home()
        self.last_rule_dir = RULES_DIR
        
        self._config_file = Path.home() / ".pdf_visual_masker_config.json"
        self._ensure_directories()
        self._load_config()

    def _ensure_directories(self):
        for dir_path in [RULES_DIR, TEMP_DIR, OUTPUTS_DIR, LOGS_DIR]:
            dir_path.mkdir(parents=True, exist_ok=True)

    def _load_config(self):
        if self._config_file.exists():
            try:
                with open(self._config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    self.language = config.get('language', DEFAULT_LANGUAGE)
                    if 'last_pdf_dir' in config:
                        self.last_pdf_dir = Path(config['last_pdf_dir'])
                    if 'last_rule_dir' in config:
                        self.last_rule_dir = Path(config['last_rule_dir'])
                    if 'filename_config' in config:
                        self.filename_config = config['filename_config']
                    logger.info(f"配置已加载: last_pdf_dir={self.last_pdf_dir}, last_rule_dir={self.last_rule_dir}")
            except Exception as e:
                logger.error(f"加载配置文件失败: {e}")
    
    def _save_config(self):
        try:
            config = {
                'language': self.language,
                'last_pdf_dir': str(self.last_pdf_dir),
                'last_rule_dir': str(self.last_rule_dir),
                'filename_config': self.filename_config
            }
            logger.info(f"保存配置: {config}")
            with open(self._config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
            logger.info(f"配置已保存到: {self._config_file}")
        except Exception as e:
            logger.error(f"保存配置文件失败: {e}")
    
    def get_filename_config(self):
        """获取文件名配置"""
        return self.filename_config
    
    def set_filename_config(self, config):
        """设置文件名配置"""
        self.filename_config = config
        self._save_config()

    def set_language(self, lang: str):
        self.language = lang
        self._save_config()

    def set_batch_threads(self, threads: int):
        self.batch_threads = max(1, min(8, threads))

    def set_last_pdf_dir(self, path: Path):
        logger.info(f"设置 PDF 目录: {path}")
        self.last_pdf_dir = path
        self._save_config()

    def set_last_rule_dir(self, path: Path):
        self.last_rule_dir = path
        self._save_config()


app_config = AppConfig()
