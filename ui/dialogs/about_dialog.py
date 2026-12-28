from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, 
                            QLabel, QPushButton, QScrollArea, QWidget)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QDesktopServices
from ui.i18n.lang_manager import lang_manager


class AboutDialog(QDialog):
    """关于对话框"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("")
        self.setMinimumSize(650, 550)
        self._setup_ui()
        self._retranslate_ui()
        lang_manager.language_changed.connect(self._retranslate_ui)
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        
        # 标题
        self._title_label = QLabel()
        self._title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_font = self._title_label.font()
        title_font.setPointSize(16)
        title_font.setBold(True)
        self._title_label.setFont(title_font)
        layout.addWidget(self._title_label)
        
        # 内容滚动区域
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        
        # 版本信息
        self._version_label = QLabel()
        self._version_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        version_font = self._version_label.font()
        version_font.setPointSize(10)
        self._version_label.setFont(version_font)
        content_layout.addWidget(self._version_label)
        
        # 分隔线
        line = QLabel("<hr>")
        content_layout.addWidget(line)
        
        # 公司介绍
        self._content_label = QLabel()
        self._content_label.setWordWrap(True)
        self._content_label.setAlignment(Qt.AlignmentFlag.AlignTop)
        content_layout.addWidget(self._content_label)
        
        # 分隔线
        line2 = QLabel("<hr>")
        content_layout.addWidget(line2)
        
        # 网址信息
        website_layout = QHBoxLayout()
        website_layout.addStretch()
        
        self._website_title_label = QLabel()
        website_layout.addWidget(self._website_title_label)
        
        self._website_label = QLabel()
        self._website_label.setOpenExternalLinks(True)
        self._website_label.setText('<a href="https://www.vatech.com.au" style="color: #0066cc;">www.vatech.com.au</a>')
        website_layout.addWidget(self._website_label)
        website_layout.addStretch()
        content_layout.addLayout(website_layout)
        
        # 技术支持邮箱
        email_layout = QHBoxLayout()
        email_layout.addStretch()
        
        self._email_title_label = QLabel()
        email_layout.addWidget(self._email_title_label)
        
        self._email_label = QLabel()
        self._email_label.setOpenExternalLinks(True)
        self._email_label.setText('<a href="mailto:qq36412314qq@gmail.com" style="color: #0066cc;">qq36412314qq@gmail.com</a>')
        email_layout.addWidget(self._email_label)
        email_layout.addStretch()
        content_layout.addLayout(email_layout)
        
        content_layout.addStretch()
        
        scroll.setWidget(content_widget)
        layout.addWidget(scroll)
        
        # 关闭按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        self._close_btn = QPushButton()
        self._close_btn.clicked.connect(self.accept)
        btn_layout.addWidget(self._close_btn)
        
        layout.addLayout(btn_layout)
    
    def _retranslate_ui(self):
        tr = lang_manager.tr
        
        self.setWindowTitle(tr("About"))
        self._title_label.setText(tr("About Title"))
        self._version_label.setText(tr("Version Number"))
        self._website_title_label.setText(tr("VATECH Website"))
        self._email_title_label.setText(tr("Technical Email"))
        
        content = tr("About Content")
        self._content_label.setText(f"<p style='line-height:1.8;'>{content}</p>")
        
        self._close_btn.setText(tr("Close"))
