from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QCheckBox, QLabel, 
    QPushButton, QGroupBox, QMessageBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from ui.i18n.lang_manager import lang_manager
from app.config.app_config import app_config


class FilenameConfigDialog(QDialog):
    """文件名配置对话框"""
    
    config_changed = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()
        self._load_config()
        self._connect_signals()
        self._retranslate_ui()
    
    def _setup_ui(self):
        self.setWindowTitle("文件名配置")
        self.setMinimumWidth(450)
        self.setMinimumHeight(350)
        
        layout = QVBoxLayout(self)
        
        # 说明标签
        self._info_label = QLabel()
        self._info_label.setWordWrap(True)
        layout.addWidget(self._info_label)
        
        # 配置组
        self._config_group = QGroupBox()
        config_layout = QVBoxLayout(self._config_group)
        
        self._original_file_check = QCheckBox()
        self._title_check = QCheckBox()
        self._subject_check = QCheckBox()
        self._date_check = QCheckBox()
        
        config_layout.addWidget(self._original_file_check)
        config_layout.addWidget(self._title_check)
        config_layout.addWidget(self._subject_check)
        config_layout.addWidget(self._date_check)
        
        config_layout.addStretch()
        layout.addWidget(self._config_group)
        
        layout.addStretch()
        
        # 按钮组
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        self._ok_btn = QPushButton()
        self._cancel_btn = QPushButton()
        
        btn_layout.addWidget(self._ok_btn)
        btn_layout.addWidget(self._cancel_btn)
        
        layout.addLayout(btn_layout)
    
    def _retranslate_ui(self):
        tr = lang_manager.tr
        self.setWindowTitle(tr("Filename Configuration"))
        self._info_label.setText(tr("Selected options will be used as filename parts"))
        self._config_group.setTitle(tr("Filename Components"))
        self._original_file_check.setText(tr("Original filename"))
        self._title_check.setText(tr("Title (from PDF)"))
        self._subject_check.setText(tr("Subject (from PDF)"))
        self._date_check.setText(tr("Date (from PDF)"))
        self._ok_btn.setText(tr("OK"))
        self._cancel_btn.setText(tr("Cancel"))
    
    def _connect_signals(self):
        lang_manager.language_changed.connect(self._retranslate_ui)
        self._ok_btn.clicked.connect(self._on_ok)
        self._cancel_btn.clicked.connect(self.reject)
    
    def _load_config(self):
        """加载配置"""
        config = app_config.get_filename_config()
        self._original_file_check.setChecked(config.get("use_original_filename", True))
        self._title_check.setChecked(config.get("use_title", False))
        self._subject_check.setChecked(config.get("use_subject", False))
        self._date_check.setChecked(config.get("use_date", False))
    
    def _on_ok(self):
        """确定按钮处理"""
        # 检查是否至少选中一项
        if not (self._original_file_check.isChecked() or 
                self._title_check.isChecked() or 
                self._subject_check.isChecked() or 
                self._date_check.isChecked()):
            QMessageBox.warning(
                self, 
                lang_manager.tr("Warning"), 
                lang_manager.tr("Please select at least one option")
            )
            return
        
        # 保存配置
        config = {
            "use_original_filename": self._original_file_check.isChecked(),
            "use_title": self._title_check.isChecked(),
            "use_subject": self._subject_check.isChecked(),
            "use_date": self._date_check.isChecked()
        }
        app_config.set_filename_config(config)
        self.config_changed.emit()
        self.accept()


if __name__ == "__main__":
    from PyQt6.QtWidgets import QApplication
    import sys
    
    app = QApplication(sys.argv)
    dialog = FilenameConfigDialog()
    dialog.show()
    sys.exit(app.exec())
