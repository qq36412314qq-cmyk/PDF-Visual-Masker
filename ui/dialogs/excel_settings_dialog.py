from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QTabWidget,
                              QWidget, QLineEdit, QPushButton, QListWidget,
                              QListWidgetItem, QMessageBox, QCheckBox, QLabel)
from PyQt6.QtCore import Qt
from app.core.excel_exporter import excel_exporter
from app.config.constants import OUTPUTS_DIR
from ui.i18n.lang_manager import lang_manager


class ExcelSettingsDialog(QDialog):
    """Excel导出设置对话框"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(lang_manager.tr("Excel Settings"))
        self.setMinimumSize(600, 500)
        
        # 存储各个标签页的控件
        self.title_list = None
        self.name_list = None
        self.date_list = None
        self.tfn_list = None
        self.our_ref_list = None
        # 包含关键词的勾选框
        self.include_keyword_title_check = None
        self.include_keyword_name_check = None
        self.include_keyword_date_check = None
        self.include_keyword_tfn_check = None
        self.include_keyword_our_ref_check = None
        
        self._setup_ui()
        self._load_settings()
    
    def _setup_ui(self):
        main_layout = QVBoxLayout(self)
        
        # 启用复选框和打开目录按钮的布局
        check_layout = QHBoxLayout()
        self.enable_check = QCheckBox(lang_manager.tr("Enable Export"))
        self.enable_check.stateChanged.connect(self._on_enable_changed)
        check_layout.addWidget(self.enable_check)
        
        open_dir_btn = QPushButton(lang_manager.tr("Open Output Folder"))
        open_dir_btn.clicked.connect(self._open_output_folder)
        check_layout.addWidget(open_dir_btn)
        check_layout.addStretch()
        
        main_layout.addLayout(check_layout)
        
        # 标签页
        self.tabs = QTabWidget()
        
        # Title标签页
        title_tab = self._create_tab(lang_manager.tr("Title Keywords"))
        self.title_list, self.include_keyword_title_check, title_widget = title_tab
        self.tabs.addTab(title_widget, lang_manager.tr("Title"))
        
        # Name标签页
        name_tab = self._create_tab(lang_manager.tr("Name Keywords"))
        self.name_list, self.include_keyword_name_check, name_widget = name_tab
        self.tabs.addTab(name_widget, lang_manager.tr("Name"))
        
        # Date标签页
        date_tab = self._create_tab(lang_manager.tr("Date Keywords"))
        self.date_list, self.include_keyword_date_check, date_widget = date_tab
        self.tabs.addTab(date_widget, lang_manager.tr("Date"))
        
        # TFN标签页
        tfn_tab = self._create_tab(lang_manager.tr("TFN Keywords"))
        self.tfn_list, self.include_keyword_tfn_check, tfn_widget = tfn_tab
        self.tabs.addTab(tfn_widget, "TFN")
        
        # Our Reference标签页
        our_ref_tab = self._create_tab(lang_manager.tr("Our Reference Keywords"))
        self.our_ref_list, self.include_keyword_our_ref_check, our_ref_widget = our_ref_tab
        self.tabs.addTab(our_ref_widget, lang_manager.tr("Our Reference"))
        
        main_layout.addWidget(self.tabs)
        
        # 按钮
        btn_layout = QHBoxLayout()
        reset_btn = QPushButton(lang_manager.tr("Reset"))
        reset_btn.clicked.connect(self._on_reset)
        close_btn = QPushButton(lang_manager.tr("Close"))
        close_btn.clicked.connect(self.accept)
        btn_layout.addWidget(reset_btn)
        btn_layout.addWidget(close_btn)
        main_layout.addLayout(btn_layout)
    
    def _create_tab(self, title):
        """创建一个标签页，返回(list_widget, include_checkbox, widget)"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        layout.addWidget(QLabel(title))
        
        # 包含关键词的勾选框
        include_check = QCheckBox(lang_manager.tr("Include Keyword"))
        layout.addWidget(include_check)
        
        list_widget = QListWidget()
        layout.addWidget(list_widget)
        
        input_layout = QHBoxLayout()
        line_edit = QLineEdit()
        line_edit.setPlaceholderText(lang_manager.tr("Add Keyword"))
        add_btn = QPushButton(lang_manager.tr("Add"))
        add_btn.clicked.connect(lambda: self._add_keyword(list_widget, line_edit))
        remove_btn = QPushButton(lang_manager.tr("Delete"))
        remove_btn.clicked.connect(lambda: self._remove_keyword(list_widget))
        
        input_layout.addWidget(line_edit)
        input_layout.addWidget(add_btn)
        input_layout.addWidget(remove_btn)
        layout.addLayout(input_layout)
        
        return list_widget, include_check, widget
    
    def _add_keyword(self, list_widget, line_edit):
        """添加关键词"""
        keyword = line_edit.text().strip()
        if keyword:
            list_widget.addItem(keyword)
            line_edit.clear()
            self._save_all()
    
    def _remove_keyword(self, list_widget):
        """删除选中的关键词"""
        current_row = list_widget.currentRow()
        if current_row >= 0:
            list_widget.takeItem(current_row)
            self._save_all()
    
    def _get_list_keywords(self, list_widget):
        """获取列表中的所有关键词"""
        keywords = []
        for i in range(list_widget.count()):
            item = list_widget.item(i)
            if item:
                keywords.append(item.text())
        return keywords
    
    def _load_settings(self):
        """加载设置"""
        enabled = excel_exporter.is_enabled()
        self.enable_check.setChecked(enabled)
        # 不要禁用标签页，允许用户随时编辑关键词
        # self.tabs.setEnabled(enabled)
        
        keywords = excel_exporter.get_keywords()
        include_settings = excel_exporter.get_include_keyword_settings()
        
        # 填充各个列表
        self.title_list.clear()
        for kw in keywords.get('title_keywords', []):
            self.title_list.addItem(kw)
        self.include_keyword_title_check.setChecked(include_settings.get('title', False))
        
        self.name_list.clear()
        for kw in keywords.get('name_keywords', []):
            self.name_list.addItem(kw)
        self.include_keyword_name_check.setChecked(include_settings.get('name', False))
        
        self.date_list.clear()
        for kw in keywords.get('date_keywords', []):
            self.date_list.addItem(kw)
        self.include_keyword_date_check.setChecked(include_settings.get('date', False))
        
        self.tfn_list.clear()
        for kw in keywords.get('tfn_keywords', []):
            self.tfn_list.addItem(kw)
        self.include_keyword_tfn_check.setChecked(include_settings.get('tfn', False))
        
        self.our_ref_list.clear()
        for kw in keywords.get('our_ref_keywords', []):
            self.our_ref_list.addItem(kw)
        self.include_keyword_our_ref_check.setChecked(include_settings.get('our_ref', False))
    
    def _on_enable_changed(self, state):
        """启用状态改变"""
        enabled = state == Qt.CheckState.Checked
        # 不要禁用标签页，允许用户随时编辑关键词
        # self.tabs.setEnabled(enabled)
        excel_exporter.set_enabled(enabled)
    
    def _save_all(self):
        """保存所有关键词"""
        title_kw = self._get_list_keywords(self.title_list)
        name_kw = self._get_list_keywords(self.name_list)
        date_kw = self._get_list_keywords(self.date_list)
        tfn_kw = self._get_list_keywords(self.tfn_list)
        our_ref_kw = self._get_list_keywords(self.our_ref_list)
        
        include_title = self.include_keyword_title_check.isChecked()
        include_name = self.include_keyword_name_check.isChecked()
        include_date = self.include_keyword_date_check.isChecked()
        include_tfn = self.include_keyword_tfn_check.isChecked()
        include_our_ref = self.include_keyword_our_ref_check.isChecked()
        
        excel_exporter.set_keywords(
            title_kw, name_kw, date_kw, tfn_kw, our_ref_kw,
            include_title, include_name, include_date, include_tfn, include_our_ref
        )
    
    def _open_output_folder(self):
        """打开 Excel 文件保存目录"""
        import os
        import subprocess
        # 确保目录存在
        OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
        if os.name == 'nt':
            os.startfile(str(OUTPUTS_DIR))
        else:
            subprocess.Popen(['xdg-open', str(OUTPUTS_DIR)])
    
    def _on_reset(self):
        """重置为默认值"""
        reply = QMessageBox.question(
            self, 
            lang_manager.tr("Confirm"),
            lang_manager.tr("Confirm Reset"),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            excel_exporter.reset_to_default()
            self._load_settings()
            QMessageBox.information(self, lang_manager.tr("Success"), lang_manager.tr("Reset Success"))
    
    def closeEvent(self, event):
        """对话框关闭时确保状态被保存"""
        # 确保当前启用状态被保存
        enabled = self.enable_check.isChecked()
        excel_exporter.set_enabled(enabled)
        # 确保所有关键词也被保存
        self._save_all()
        super().closeEvent(event)
        event.accept()
