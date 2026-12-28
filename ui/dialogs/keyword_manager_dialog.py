from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QTabWidget, QWidget,
    QListWidget, QPushButton, QLabel, QLineEdit, 
    QMessageBox, QFileDialog, QSplitter
)
from PyQt6.QtCore import Qt, pyqtSignal
from pathlib import Path
from typing import List
import json
from ui.i18n.lang_manager import lang_manager
from app.core.document_parser import document_parser


class KeywordManagerDialog(QDialog):
    """关键词库管理对话框"""
    
    keywords_changed = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()
        self._connect_signals()
        self._load_current_keywords()
        self._retranslate_ui()
    
    def _setup_ui(self):
        self.setWindowTitle("关键词库管理")
        self.setMinimumWidth(800)
        self.setMinimumHeight(600)
        
        layout = QVBoxLayout(self)
        
        # 标签页
        self._tab_widget = QTabWidget()
        
        # 标题关键词标签页
        self._title_tab = QWidget()
        title_layout = QVBoxLayout(self._title_tab)
        
        self._title_label = QLabel()
        title_layout.addWidget(self._title_label)
        
        title_input_layout = QHBoxLayout()
        self._title_input = QLineEdit()
        self._add_title_btn = QPushButton("+")
        title_input_layout.addWidget(self._title_input)
        title_input_layout.addWidget(self._add_title_btn)
        title_layout.addLayout(title_input_layout)
        
        self._title_list = QListWidget()
        title_layout.addWidget(self._title_list)
        
        title_btn_layout = QHBoxLayout()
        self._remove_title_btn = QPushButton()
        self._clear_title_btn = QPushButton()
        title_btn_layout.addWidget(self._remove_title_btn)
        title_btn_layout.addWidget(self._clear_title_btn)
        title_btn_layout.addStretch()
        title_layout.addLayout(title_btn_layout)
        
        # 主体关键词标签页
        self._subject_tab = QWidget()
        subject_layout = QVBoxLayout(self._subject_tab)
        
        self._subject_label = QLabel()
        subject_layout.addWidget(self._subject_label)
        
        subject_input_layout = QHBoxLayout()
        self._subject_input = QLineEdit()
        self._add_subject_btn = QPushButton("+")
        subject_input_layout.addWidget(self._subject_input)
        subject_input_layout.addWidget(self._add_subject_btn)
        subject_layout.addLayout(subject_input_layout)
        
        self._subject_list = QListWidget()
        subject_layout.addWidget(self._subject_list)
        
        subject_btn_layout = QHBoxLayout()
        self._remove_subject_btn = QPushButton()
        self._clear_subject_btn = QPushButton()
        subject_btn_layout.addWidget(self._remove_subject_btn)
        subject_btn_layout.addWidget(self._clear_subject_btn)
        subject_btn_layout.addStretch()
        subject_layout.addLayout(subject_btn_layout)
        
        # 日期关键词标签页
        self._date_tab = QWidget()
        date_layout = QVBoxLayout(self._date_tab)
        
        self._date_label = QLabel()
        date_layout.addWidget(self._date_label)
        
        date_input_layout = QHBoxLayout()
        self._date_input = QLineEdit()
        self._add_date_btn = QPushButton("+")
        date_input_layout.addWidget(self._date_input)
        date_input_layout.addWidget(self._add_date_btn)
        date_layout.addLayout(date_input_layout)
        
        self._date_list = QListWidget()
        date_layout.addWidget(self._date_list)
        
        date_btn_layout = QHBoxLayout()
        self._remove_date_btn = QPushButton()
        self._clear_date_btn = QPushButton()
        date_btn_layout.addWidget(self._remove_date_btn)
        date_btn_layout.addWidget(self._clear_date_btn)
        date_btn_layout.addStretch()
        date_layout.addLayout(date_btn_layout)
        
        self._tab_widget.addTab(self._title_tab, "")
        self._tab_widget.addTab(self._subject_tab, "")
        self._tab_widget.addTab(self._date_tab, "")
        
        layout.addWidget(self._tab_widget)
        
        # 底部按钮
        btn_layout = QHBoxLayout()
        
        self._load_btn = QPushButton()
        self._save_btn = QPushButton()
        self._reset_btn = QPushButton()
        self._filename_config_btn = QPushButton()
        
        btn_layout.addWidget(self._load_btn)
        btn_layout.addWidget(self._save_btn)
        btn_layout.addWidget(self._reset_btn)
        btn_layout.addWidget(self._filename_config_btn)
        btn_layout.addStretch()
        
        self._ok_btn = QPushButton()
        self._cancel_btn = QPushButton()
        
        btn_layout.addWidget(self._ok_btn)
        btn_layout.addWidget(self._cancel_btn)
        
        layout.addLayout(btn_layout)
    
    def _retranslate_ui(self):
        tr = lang_manager.tr
        self.setWindowTitle(tr("关键词库管理"))
        self._title_label.setText(tr("标题关键词库"))
        self._add_title_btn.setText(tr("添加"))
        self._remove_title_btn.setText(tr("删除"))
        self._clear_title_btn.setText(tr("清空"))
        self._subject_label.setText(tr("主体关键词库"))
        self._add_subject_btn.setText(tr("添加"))
        self._remove_subject_btn.setText(tr("删除"))
        self._clear_subject_btn.setText(tr("清空"))
        self._date_label.setText(tr("日期关键词库"))
        self._add_date_btn.setText(tr("添加"))
        self._remove_date_btn.setText(tr("删除"))
        self._clear_date_btn.setText(tr("清空"))
        self._tab_widget.setTabText(0, tr("标题关键词"))
        self._tab_widget.setTabText(1, tr("主体关键词"))
        self._tab_widget.setTabText(2, tr("日期关键词"))
        self._load_btn.setText(tr("加载"))
        self._save_btn.setText(tr("保存"))
        self._reset_btn.setText(tr("重置"))
        self._filename_config_btn.setText(tr("文件名配置"))
        self._ok_btn.setText(tr("确定"))
        self._cancel_btn.setText(tr("取消"))
    
    def _connect_signals(self):
        lang_manager.language_changed.connect(self._retranslate_ui)
        
        # 标题关键词
        self._add_title_btn.clicked.connect(self._add_title_keyword)
        self._remove_title_btn.clicked.connect(self._remove_title_keyword)
        self._clear_title_btn.clicked.connect(self._clear_title_keywords)
        self._title_input.returnPressed.connect(self._add_title_keyword)
        
        # 主体关键词
        self._add_subject_btn.clicked.connect(self._add_subject_keyword)
        self._remove_subject_btn.clicked.connect(self._remove_subject_keyword)
        self._clear_subject_btn.clicked.connect(self._clear_subject_keywords)
        self._subject_input.returnPressed.connect(self._add_subject_keyword)
        
        # 日期关键词
        self._add_date_btn.clicked.connect(self._add_date_keyword)
        self._remove_date_btn.clicked.connect(self._remove_date_keyword)
        self._clear_date_btn.clicked.connect(self._clear_date_keywords)
        self._date_input.returnPressed.connect(self._add_date_keyword)
        
        # 文件操作
        self._load_btn.clicked.connect(self._load_keywords)
        self._save_btn.clicked.connect(self._save_keywords)
        self._reset_btn.clicked.connect(self._reset_keywords)
        
        # 文件名配置
        self._filename_config_btn.clicked.connect(self._open_filename_config)
        
        # 对话框按钮
        self._ok_btn.clicked.connect(self._on_ok)
        self._cancel_btn.clicked.connect(self.reject)
    
    def _load_current_keywords(self):
        """加载当前关键词库"""
        # 加载标题关键词
        self._title_list.clear()
        for keyword in document_parser.title_keywords:
            self._title_list.addItem(keyword)
        
        # 加载主体关键词
        self._subject_list.clear()
        for keyword in document_parser.subject_keywords:
            self._subject_list.addItem(keyword)
        
        # 加载日期关键词
        self._date_list.clear()
        for keyword in document_parser.date_keywords:
            self._date_list.addItem(keyword)
    
    def _add_title_keyword(self):
        """添加标题关键词"""
        keyword = self._title_input.text().strip()
        if keyword:
            document_parser.add_title_keyword(keyword)
            self._load_current_keywords()
            self._title_input.clear()
    
    def _remove_title_keyword(self):
        """删除选中的标题关键词"""
        current_row = self._title_list.currentRow()
        if current_row >= 0:
            # 先更新列表
            title_keywords = []
            for i in range(self._title_list.count()):
                if i != current_row:
                    title_keywords.append(self._title_list.item(i).text())
            document_parser.set_title_keywords(title_keywords)
            self._load_current_keywords()
    
    def _clear_title_keywords(self):
        """清空标题关键词"""
        reply = QMessageBox.question(
            self, 
            lang_manager.tr("Confirm"), 
            lang_manager.tr("Clear All Title Keywords?"),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            document_parser.set_title_keywords([])
            self._load_current_keywords()
    
    def _add_subject_keyword(self):
        """添加主体关键词"""
        keyword = self._subject_input.text().strip()
        if keyword:
            document_parser.add_subject_keyword(keyword)
            self._load_current_keywords()
            self._subject_input.clear()
    
    def _remove_subject_keyword(self):
        """删除选中的主体关键词"""
        current_row = self._subject_list.currentRow()
        if current_row >= 0:
            # 先更新列表
            subject_keywords = []
            for i in range(self._subject_list.count()):
                if i != current_row:
                    subject_keywords.append(self._subject_list.item(i).text())
            document_parser.set_subject_keywords(subject_keywords)
            self._load_current_keywords()
    
    def _clear_subject_keywords(self):
        """清空主体关键词"""
        reply = QMessageBox.question(
            self, 
            lang_manager.tr("Confirm"), 
            lang_manager.tr("Clear All Subject Keywords?"),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            document_parser.set_subject_keywords([])
            self._load_current_keywords()
    
    def _add_date_keyword(self):
        """添加日期关键词"""
        keyword = self._date_input.text().strip()
        if keyword:
            document_parser.add_date_keyword(keyword)
            self._load_current_keywords()
            self._date_input.clear()
    
    def _remove_date_keyword(self):
        """删除选中的日期关键词"""
        current_row = self._date_list.currentRow()
        if current_row >= 0:
            # 先更新列表
            date_keywords = []
            for i in range(self._date_list.count()):
                if i != current_row:
                    date_keywords.append(self._date_list.item(i).text())
            document_parser.set_date_keywords(date_keywords)
            self._load_current_keywords()
    
    def _clear_date_keywords(self):
        """清空日期关键词"""
        reply = QMessageBox.question(
            self, 
            lang_manager.tr("Confirm"), 
            lang_manager.tr("Clear All Date Keywords?"),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            document_parser.set_date_keywords([])
            self._load_current_keywords()
    
    def _load_keywords(self):
        """从文件加载关键词库"""
        tr = lang_manager.tr
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            tr("Load Keyword Library"),
            "",
            tr("JSON Files (*.json)")
        )
        if file_path:
            try:
                document_parser.load_keywords_from_file(Path(file_path))
                self._load_current_keywords()
                QMessageBox.information(self, tr("Success"), tr("Keyword library loaded successfully!"))
            except Exception as e:
                QMessageBox.warning(self, tr("Error"), tr("Load failed: {0}").format(str(e)))
    
    def _save_keywords(self):
        """保存关键词库到文件"""
        tr = lang_manager.tr
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            tr("Save Keyword Library"),
            "",
            tr("JSON Files (*.json)")
        )
        if file_path:
            try:
                # 更新当前解析器关键词
                self._update_keywords_from_ui()
                document_parser.save_keywords_to_file(Path(file_path))
                QMessageBox.information(self, tr("Success"), tr("Keyword library saved successfully!"))
            except Exception as e:
                QMessageBox.warning(self, tr("Error"), tr("Save failed: {0}").format(str(e)))
    
    def _reset_keywords(self):
        """重置为默认关键词库"""
        tr = lang_manager.tr
        reply = QMessageBox.question(
            self, 
            tr("Confirm"), 
            tr("Reset to Default?"),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            document_parser.reset_to_default()
            self._load_current_keywords()
            QMessageBox.information(self, tr("Success"), tr("Keyword library has been reset!"))
    
    def _update_keywords_from_ui(self):
        """从UI更新关键词到解析器"""
        # 标题关键词
        title_keywords = []
        for i in range(self._title_list.count()):
            title_keywords.append(self._title_list.item(i).text())
        document_parser.set_title_keywords(title_keywords)
        
        # 主体关键词
        subject_keywords = []
        for i in range(self._subject_list.count()):
            subject_keywords.append(self._subject_list.item(i).text())
        document_parser.set_subject_keywords(subject_keywords)
        
        # 日期关键词
        date_keywords = []
        for i in range(self._date_list.count()):
            date_keywords.append(self._date_list.item(i).text())
        document_parser.set_date_keywords(date_keywords)
    
    def _open_filename_config(self):
        """打开文件名配置对话框"""
        from .filename_config_dialog import FilenameConfigDialog
        dialog = FilenameConfigDialog(self)
        dialog.exec()
    
    def _on_ok(self):
        """确定按钮处理"""
        self._update_keywords_from_ui()
        self.keywords_changed.emit()
        self.accept()


# 测试函数
if __name__ == "__main__":
    from PyQt6.QtWidgets import QApplication
    import sys
    
    app = QApplication(sys.argv)
    dialog = KeywordManagerDialog()
    dialog.show()
    sys.exit(app.exec())
