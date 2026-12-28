#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PDF Visual Masker - 启动文件
预加载关键模块，避免打包后导入问题
"""
# 第一步：预加载关键模块，确保它们在 PyInstaller 打包时被正确识别
try:
    import platformdirs
except ImportError:
    pass

try:
    import pkg_resources
except ImportError:
    pass

try:
    import importlib_metadata
except ImportError:
    pass

# 第二步：正常启动程序
import sys
import logging
from pathlib import Path
from PyQt6.QtWidgets import QApplication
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
        
        window = MainWindow()
        window.show()
        
        logger.info("主窗口已显示")
        sys.exit(app.exec())
    except Exception as e:
        logger.exception("程序异常退出")
        raise

if __name__ == "__main__":
    main()
