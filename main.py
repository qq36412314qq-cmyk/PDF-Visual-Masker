import sys
import logging
from pathlib import Path
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QIcon
from ui.main_window import MainWindow
from app.config.app_config import app_config

# 配置日志输出到文件
log_dir = Path("resources/logs")
log_dir.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_dir / "debug.log", encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger("main")
logger.info("程序启动")

def main():
    try:
        app = QApplication(sys.argv)
        app.setApplicationName("PDF Visual Masker")
        
        # 设置应用图标
        icon_path = Path(__file__).parent / "ui" / "assets" / "icons" / "app_icon_32.ico"
        if icon_path.exists():
            app.setWindowIcon(QIcon(str(icon_path)))
            logger.info(f"应用图标已加载: {icon_path}")
        else:
            logger.warning(f"应用图标未找到: {icon_path}")
        
        # 从配置中加载语言设置
        from ui.i18n.lang_manager import lang_manager
        lang_manager.init_language(app_config.language)
        
        window = MainWindow()
        window.show()
        
        logger.info("主窗口已显示")
        sys.exit(app.exec())
    except Exception as e:
        logger.exception("程序异常退出")
        raise

if __name__ == "__main__":
    main()