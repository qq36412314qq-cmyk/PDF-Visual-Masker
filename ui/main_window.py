from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                              QListWidget, QListWidgetItem, QPushButton, QSplitter, QFileDialog,
                              QMenuBar, QMenu, QProgressBar, QLabel, QSpinBox,
                              QMessageBox, QTabWidget, QDialog, QGroupBox, QLineEdit)
from PyQt6.QtCore import Qt, QObject, pyqtSignal
from pathlib import Path
from typing import List, Optional
from ui.components.coordinate_picker import CoordinatePicker
from ui.components.rule_widget import RuleWidget
from ui.i18n.lang_manager import lang_manager
from ui.dialogs.help_dialog import HelpDialog
from ui.dialogs.keyword_manager_dialog import KeywordManagerDialog
from app.batch.task_runner import MaskTaskThread
from app.core.pdf_core import PDFCore
from app.core.rule_core import RuleCore
from app.core.document_parser import document_parser
from app.config.app_config import app_config
from app.config.constants import OUTPUTS_DIR


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self._pdf_files: List[Path] = []
        self._rule_core = RuleCore()
        self._current_pdf: Optional[PDFCore] = None
        self._current_page = 0
        self._task_thread: Optional[MaskTaskThread] = None
        self._masked_files = set()  # 存储已脱敏文件的绝对路径
        self._help_dialog = None
        self._picker = None  # 先初始化为 None
        self._page_label = None  # 先初始化为 None
        
        # 保存 UI 元素的引用，方便重新翻译
        self._ui_elements = {}
        
        self._setup_ui()
        self._setup_menu()
        self._connect_signals()
        self._retranslate_ui()
        self._refresh_processed_list()
        self._load_saved_rules()  # 加载上次保存的规则
        self.resize(1200, 800)

    def _setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        
        # 左侧文件选择区
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        
        self._ui_elements['file_selection_group'] = QGroupBox()
        file_group_layout = QVBoxLayout(self._ui_elements['file_selection_group'])
        
        self._file_tab_widget = QTabWidget()
        self._file_tab_widget.currentChanged.connect(self._on_tab_changed)
        
        # 待处理选项卡
        pending_widget = QWidget()
        pending_layout = QVBoxLayout(pending_widget)
        
        self._ui_elements['pdf_files_label'] = QLabel()
        pending_layout.addWidget(self._ui_elements['pdf_files_label'])
        
        self._pdf_list = QListWidget()
        self._pdf_list.currentRowChanged.connect(self._on_pdf_selected)
        pending_layout.addWidget(self._pdf_list)
        
        pdf_btn_layout = QHBoxLayout()
        self._ui_elements['add_file_btn'] = QPushButton()
        self._ui_elements['add_file_btn'].clicked.connect(self._add_file)
        self._ui_elements['add_folder_btn'] = QPushButton()
        self._ui_elements['add_folder_btn'].clicked.connect(self._add_folder)
        self._ui_elements['remove_file_btn'] = QPushButton()
        self._ui_elements['remove_file_btn'].clicked.connect(self._remove_file)
        pdf_btn_layout.addWidget(self._ui_elements['add_file_btn'])
        pdf_btn_layout.addWidget(self._ui_elements['add_folder_btn'])
        pdf_btn_layout.addWidget(self._ui_elements['remove_file_btn'])
        pending_layout.addLayout(pdf_btn_layout)
        
        self._file_tab_widget.addTab(pending_widget, "")
        
        # 已处理选项卡
        processed_widget = QWidget()
        processed_layout = QVBoxLayout(processed_widget)
        
        self._ui_elements['processed_files_label'] = QLabel()
        processed_layout.addWidget(self._ui_elements['processed_files_label'])
        
        self._processed_list = QListWidget()
        self._processed_list.currentRowChanged.connect(self._on_processed_pdf_selected)
        processed_layout.addWidget(self._processed_list)
        
        processed_btn_layout = QHBoxLayout()
        self._ui_elements['refresh_processed_btn'] = QPushButton()
        self._ui_elements['refresh_processed_btn'].clicked.connect(self._refresh_processed_list)
        self._ui_elements['open_processed_btn'] = QPushButton()
        self._ui_elements['open_processed_btn'].clicked.connect(self._open_processed_file)
        processed_btn_layout.addWidget(self._ui_elements['refresh_processed_btn'])
        processed_btn_layout.addWidget(self._ui_elements['open_processed_btn'])
        processed_layout.addLayout(processed_btn_layout)
        
        self._file_tab_widget.addTab(processed_widget, "")
        
        file_group_layout.addWidget(self._file_tab_widget)
        
        self._processed_files: List[Path] = []
        
        left_layout.addWidget(self._ui_elements['file_selection_group'])
        
        # 标题采集区
        self._ui_elements['title_collection_group'] = QGroupBox()
        title_group_layout = QVBoxLayout(self._ui_elements['title_collection_group'])
        
        self._ui_elements['title_label'] = QLabel()
        title_group_layout.addWidget(self._ui_elements['title_label'])
        
        self._title_input = QLineEdit()
        self._title_input.setPlaceholderText("")
        title_group_layout.addWidget(self._title_input)
        
        self._ui_elements['subject_label'] = QLabel()
        title_group_layout.addWidget(self._ui_elements['subject_label'])
        
        self._subject_input = QLineEdit()
        self._subject_input.setPlaceholderText("")
        title_group_layout.addWidget(self._subject_input)
        
        # 按钮区
        title_btn_layout = QHBoxLayout()
        self._ui_elements['collect_title_btn'] = QPushButton()
        self._ui_elements['collect_title_btn'].clicked.connect(self._on_collect_title_clicked)
        title_btn_layout.addWidget(self._ui_elements['collect_title_btn'])
        
        self._ui_elements['parse_doc_btn'] = QPushButton()
        self._ui_elements['parse_doc_btn'].clicked.connect(self._on_parse_doc_clicked)
        title_btn_layout.addWidget(self._ui_elements['parse_doc_btn'])
        
        title_group_layout.addLayout(title_btn_layout)
        
        left_layout.addWidget(self._ui_elements['title_collection_group'])
        
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.addWidget(left_widget)
        
        # 中间预览区
        center_widget = QWidget()
        center_layout = QVBoxLayout(center_widget)
        
        self._ui_elements['preview_group'] = QGroupBox()
        preview_group_layout = QVBoxLayout(self._ui_elements['preview_group'])
        
        self._ui_elements['preview_label'] = QLabel()
        preview_group_layout.addWidget(self._ui_elements['preview_label'])
        
        self._picker = CoordinatePicker()
        self._picker.setMinimumSize(700, 600)
        preview_group_layout.addWidget(self._picker)
        
        nav_layout = QHBoxLayout()
        self._ui_elements['prev_btn'] = QPushButton()
        self._ui_elements['prev_btn'].clicked.connect(self._prev_page)
        self._ui_elements['next_btn'] = QPushButton()
        self._ui_elements['next_btn'].clicked.connect(self._next_page)
        self._page_label = QLabel("Page: 0 / 0")
        nav_layout.addWidget(self._ui_elements['prev_btn'])
        nav_layout.addWidget(self._page_label)
        nav_layout.addWidget(self._ui_elements['next_btn'])
        self._ui_elements['clear_sel_btn'] = QPushButton()
        self._ui_elements['clear_sel_btn'].clicked.connect(self._picker.clear_selections)
        nav_layout.addWidget(self._ui_elements['clear_sel_btn'])
        preview_group_layout.addLayout(nav_layout)
        
        center_layout.addWidget(self._ui_elements['preview_group'])
        
        splitter.addWidget(center_widget)
        
        # 右侧规则区、配置区和操作区（上下排列）
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        
        # 规则区
        self._ui_elements['rule_group'] = QGroupBox()
        rule_group_layout = QVBoxLayout(self._ui_elements['rule_group'])
        
        self._ui_elements['rule_label'] = QLabel()
        rule_group_layout.addWidget(self._ui_elements['rule_label'])
        
        self._rule_widget = RuleWidget(self._rule_core)
        self._rule_widget._add_btn.clicked.connect(self._add_rule)
        self._rule_widget._edit_btn.clicked.connect(self._edit_rule)
        self._rule_widget._delete_btn.clicked.connect(self._delete_rule)
        self._rule_widget.rule_selected.connect(self._on_rule_selected)
        rule_group_layout.addWidget(self._rule_widget)
        
        right_layout.addWidget(self._ui_elements['rule_group'])
        
        # 配置区
        self._ui_elements['config_group'] = QGroupBox()
        config_group_layout = QVBoxLayout(self._ui_elements['config_group'])
        
        self._ui_elements['mosaic_width_label'] = QLabel()
        config_group_layout.addWidget(self._ui_elements['mosaic_width_label'])
        self._ui_elements['mosaic_width_spin'] = QSpinBox()
        self._ui_elements['mosaic_width_spin'].setRange(0, 1000)
        self._ui_elements['mosaic_width_spin'].setValue(0)
        self._ui_elements['mosaic_width_spin'].valueChanged.connect(self._update_mosaic_limits)
        config_group_layout.addWidget(self._ui_elements['mosaic_width_spin'])
        
        self._ui_elements['mosaic_height_label'] = QLabel()
        config_group_layout.addWidget(self._ui_elements['mosaic_height_label'])
        self._ui_elements['mosaic_height_spin'] = QSpinBox()
        self._ui_elements['mosaic_height_spin'].setRange(0, 1000)
        self._ui_elements['mosaic_height_spin'].setValue(0)
        self._ui_elements['mosaic_height_spin'].valueChanged.connect(self._update_mosaic_limits)
        config_group_layout.addWidget(self._ui_elements['mosaic_height_spin'])
        
        right_layout.addWidget(self._ui_elements['config_group'])
        
        # 操作区
        self._ui_elements['action_group'] = QGroupBox()
        action_group_layout = QVBoxLayout(self._ui_elements['action_group'])
        
        self._ui_elements['action_label'] = QLabel()
        action_group_layout.addWidget(self._ui_elements['action_label'])
        
        self._progress = QProgressBar()
        self._progress.setMaximum(100)
        action_group_layout.addWidget(self._progress)
        
        btn_layout = QHBoxLayout()
        self._ui_elements['start_current_btn'] = QPushButton()
        self._ui_elements['start_current_btn'].clicked.connect(self._start_masking_current)
        self._ui_elements['start_all_btn'] = QPushButton()
        self._ui_elements['start_all_btn'].clicked.connect(self._start_masking_all)
        self._ui_elements['stop_btn'] = QPushButton()
        self._ui_elements['stop_btn'].clicked.connect(self._stop_masking)
        self._ui_elements['stop_btn'].setEnabled(False)
        btn_layout.addWidget(self._ui_elements['start_current_btn'])
        btn_layout.addWidget(self._ui_elements['start_all_btn'])
        btn_layout.addWidget(self._ui_elements['stop_btn'])
        action_group_layout.addLayout(btn_layout)
        
        right_layout.addWidget(self._ui_elements['action_group'])
        
        splitter.addWidget(right_widget)
        
        # 设置分割器比例
        splitter.setSizes([200, 700, 240])
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 5)
        splitter.setStretchFactor(2, 1)
        
        main_layout.addWidget(splitter)

    def _setup_menu(self):
        menubar = self.menuBar()
        
        self._file_menu = menubar.addMenu("")
        self._ui_elements['add_file_action'] = self._file_menu.addAction("")
        self._ui_elements['add_file_action'].triggered.connect(self._add_file)
        self._ui_elements['add_folder_action'] = self._file_menu.addAction("")
        self._ui_elements['add_folder_action'].triggered.connect(self._add_folder)
        self._file_menu.addSeparator()
        self._ui_elements['open_output_action'] = self._file_menu.addAction("")
        self._ui_elements['open_output_action'].triggered.connect(self._open_output_dir)
        self._file_menu.addSeparator()
        self._ui_elements['exit_action'] = self._file_menu.addAction("")
        self._ui_elements['exit_action'].triggered.connect(self.close)
        
        self._rule_menu = menubar.addMenu("")
        self._ui_elements['new_rule_action'] = self._rule_menu.addAction("")
        self._ui_elements['new_rule_action'].triggered.connect(self._add_rule)
        self._ui_elements['import_rule_action'] = self._rule_menu.addAction("")
        self._ui_elements['import_rule_action'].triggered.connect(self._import_rule)
        self._ui_elements['export_rule_action'] = self._rule_menu.addAction("")
        self._ui_elements['export_rule_action'].triggered.connect(self._export_rule)
        
        self._settings_menu = menubar.addMenu("")
        self._lang_menu = self._settings_menu.addMenu("")
        self._ui_elements['lang_zh_action'] = self._lang_menu.addAction("中文")
        self._ui_elements['lang_zh_action'].triggered.connect(lambda: self._set_language("zh_CN"))
        self._ui_elements['lang_en_action'] = self._lang_menu.addAction("English")
        self._ui_elements['lang_en_action'].triggered.connect(lambda: self._set_language("en_US"))
        self._settings_menu.addSeparator()
        self._ui_elements['keyword_manager_action'] = self._settings_menu.addAction("")
        self._ui_elements['keyword_manager_action'].triggered.connect(self._show_keyword_manager)
        self._ui_elements['clean_action'] = self._settings_menu.addAction("")
        self._ui_elements['clean_action'].triggered.connect(self._show_clean_dialog)
        self._settings_menu.addSeparator()
        self._ui_elements['excel_settings_action'] = self._settings_menu.addAction("")
        self._ui_elements['excel_settings_action'].triggered.connect(self._show_excel_settings)
        self._settings_menu.addSeparator()
        self._ui_elements['help_action'] = self._settings_menu.addAction("")
        self._ui_elements['help_action'].triggered.connect(self._show_help)
        self._settings_menu.addSeparator()
        self._ui_elements['about_action'] = self._settings_menu.addAction("")
        self._ui_elements['about_action'].triggered.connect(self._show_about)

    def _connect_signals(self):
        lang_manager.language_changed.connect(self._on_language_changed)
        self._picker.text_extracted.connect(self._on_text_extracted)
        self._picker.title_mode_ended.connect(self._on_title_mode_ended)
        self._picker.selections_changed.connect(self._on_selections_changed)

    def _retranslate_ui(self):
        tr = lang_manager.tr
        
        self.setWindowTitle(tr("Main Window Title"))
        self._file_menu.setTitle(tr("File"))
        self._ui_elements['add_file_action'].setText(tr("Add File"))
        self._ui_elements['add_folder_action'].setText(tr("Add Folder"))
        self._ui_elements['open_output_action'].setText(tr("Open Output Dir"))
        self._ui_elements['exit_action'].setText(tr("Exit"))
        
        self._rule_menu.setTitle(tr("Rule"))
        self._ui_elements['new_rule_action'].setText(tr("New Rule"))
        self._ui_elements['import_rule_action'].setText(tr("Import Rule"))
        self._ui_elements['export_rule_action'].setText(tr("Export Rule"))
        
        self._settings_menu.setTitle(tr("Settings"))
        self._lang_menu.setTitle(tr("Language"))
        self._ui_elements['keyword_manager_action'].setText(tr("Keyword Library"))
        self._ui_elements['clean_action'].setText(tr("Clean"))
        self._ui_elements['excel_settings_action'].setText(tr("Excel Settings"))
        self._ui_elements['help_action'].setText(tr("Help"))
        self._ui_elements['about_action'].setText(tr("About"))
        
        self._ui_elements['file_selection_group'].setTitle(tr("File Selection Area"))
        self._file_tab_widget.setTabText(0, tr("Pending"))
        self._file_tab_widget.setTabText(1, tr("Processed"))
        self._ui_elements['pdf_files_label'].setText(tr("PDF Files"))
        self._ui_elements['processed_files_label'].setText(tr("Processed Files"))
        self._ui_elements['add_file_btn'].setText(tr("Add File"))
        self._ui_elements['add_folder_btn'].setText(tr("Add Folder"))
        self._ui_elements['remove_file_btn'].setText(tr("Remove"))
        self._ui_elements['refresh_processed_btn'].setText(tr("Refresh"))
        self._ui_elements['open_processed_btn'].setText(tr("Open Dir"))
        
        self._ui_elements['title_collection_group'].setTitle(tr("Title & Subject Collection"))
        self._ui_elements['title_label'].setText(tr("Document Title"))
        self._title_input.setPlaceholderText(tr("Extracted title will appear here"))
        self._ui_elements['subject_label'].setText(tr("Document Subject"))
        self._subject_input.setPlaceholderText(tr("Extracted subject will appear here"))
        self._ui_elements['collect_title_btn'].setText(tr("Select from PDF"))
        self._ui_elements['parse_doc_btn'].setText(tr("Auto Parse"))
        
        self._ui_elements['preview_group'].setTitle(tr("Preview Area"))
        self._ui_elements['prev_btn'].setText("< Prev")
        self._ui_elements['next_btn'].setText("Next >")
        self._ui_elements['clear_sel_btn'].setText(tr("Clear Selections"))
        
        self._ui_elements['rule_group'].setTitle(tr("Rule Area"))
        self._ui_elements['config_group'].setTitle(tr("Configuration Area"))
        self._ui_elements['mosaic_width_label'].setText(tr("Mosaic Width Limit"))
        self._ui_elements['mosaic_height_label'].setText(tr("Mosaic Height Limit"))
        self._ui_elements['action_group'].setTitle(tr("Operation Area"))
        self._ui_elements['action_label'].setText(tr("Progress"))
        self._ui_elements['start_current_btn'].setText(tr("Mask Current File"))
        self._ui_elements['start_all_btn'].setText(tr("Mask All Files"))
        self._ui_elements['stop_btn'].setText(tr("Stop"))
        # 刷新文件列表显示（语言切换时）
        self._refresh_file_list()
    
    def _show_help(self):
        if self._help_dialog is None:
            self._help_dialog = HelpDialog(self)
        self._help_dialog.show()
    
    def _show_keyword_manager(self):
        tr = lang_manager.tr
        dialog = KeywordManagerDialog(self)
        dialog.exec()
    
    def _show_clean_dialog(self):
        from ui.dialogs.clean_dialog import CleanDialog
        dialog = CleanDialog(self)
        dialog.exec()
    
    def _show_excel_settings(self):
        from ui.dialogs.excel_settings_dialog import ExcelSettingsDialog
        dialog = ExcelSettingsDialog(self)
        dialog.exec()
    
    def _show_about(self):
        from ui.dialogs.about_dialog import AboutDialog
        dialog = AboutDialog(self)
        dialog.exec()
    
    def _on_parse_doc_clicked(self):
        tr = lang_manager.tr
        current_idx = self._pdf_list.currentRow()
        if current_idx < 0 or current_idx >= len(self._pdf_files):
            QMessageBox.warning(self, tr("Warning"), tr("Please select a PDF file first"))
            return
        
        pdf_path = self._pdf_files[current_idx]
        
        try:
            result = document_parser.parse_document(pdf_path)
            
            if not result.get("success", False):
                error_msg = result.get("error", tr("Failed to parse document"))
                QMessageBox.warning(self, tr("Warning"), error_msg)
                return
            
            title = result.get("title", "")
            subject = result.get("subject", "")
            
            if title:
                self._title_input.setText(title)
            if subject:
                self._subject_input.setText(subject)
            
            if title or subject:
                msg = tr("Document parsed successfully")
                if title and subject:
                    msg += f"\n{tr('Title')}: {title}\n{tr('Subject')}: {subject}"
                elif title:
                    msg += f"\n{tr('Title')}: {title}"
                elif subject:
                    msg += f"\n{tr('Subject')}: {subject}"
                QMessageBox.information(self, tr("Success"), msg)
            else:
                QMessageBox.information(self, tr("Notice"), tr("Document parsed, but no title or subject found"))
                
        except Exception as e:
            QMessageBox.warning(self, tr("Error"), tr("Failed to parse document: ") + str(e))
    
    def _on_pdf_selected(self, index):
        if index >= 0 and index < len(self._pdf_files):
            self._load_pdf(index)
            # 清空标题和主体采集区输入框
            self._title_input.clear()
            self._subject_input.clear()
    
    def _on_tab_changed(self, index):
        # 标签页切换时，根据当前标签页加载对应选中的文件
        # 添加安全检查，防止在初始化阶段出错
        if not hasattr(self, '_pdf_list') or not hasattr(self, '_processed_list'):
            return
            
        if index == 0:  # 待处理选项卡
            current_idx = self._pdf_list.currentRow()
            if current_idx >= 0 and current_idx < len(self._pdf_files):
                self._load_pdf(current_idx)
                self._title_input.clear()
                self._subject_input.clear()
            else:
                # 如果待处理列表中没有选中文件，清空预览
                self._clear_preview()
        elif index == 1:  # 已处理选项卡
            current_idx = self._processed_list.currentRow()
            if current_idx >= 0 and current_idx < len(self._processed_files):
                self._on_processed_pdf_selected(current_idx)
            else:
                # 如果已处理列表中没有选中文件，清空预览
                self._clear_preview()
    
    def _clear_preview(self):
        # 清空预览
        if self._current_pdf:
            self._current_pdf.close()
            self._current_pdf = None
        self._current_page = 0
        if self._picker:
            self._picker.clear_selections()
        if self._page_label:
            self._page_label.setText("Page: 0 / 0")

    def _on_language_changed(self):
        self._retranslate_ui()
    
    def _on_text_extracted(self, text: str):
        # 净化文字，去除换行符等，方便作为文件名
        cleaned_text = text.replace('\n', ' ').replace('\r', '').replace('\t', ' ')
        cleaned_text = cleaned_text.strip()
        self._title_input.setText(cleaned_text)
    
    def _on_collect_title_clicked(self):
        self._picker.set_title_mode(True)
        self._ui_elements['collect_title_btn'].setEnabled(False)
        self._ui_elements['collect_title_btn'].setText(lang_manager.tr("采集标题中..."))
    
    def _on_title_mode_ended(self):
        self._ui_elements['collect_title_btn'].setEnabled(True)
        self._ui_elements['collect_title_btn'].setText(lang_manager.tr("采集标题"))
    
    def _on_selections_changed(self):
        """当选择区域改变时，自动更新当前选中的规则"""
        import logging
        logger = logging.getLogger("pdf_masker")
        
        # 获取当前选择的规则
        current_rule_index = self._rule_widget._list.currentRow()
        if current_rule_index < 0:
            logger.info("[MainWindow] No rule selected, skipping auto update")
            return
        
        rule_id = list(self._rule_widget._rules.keys())[current_rule_index]
        rule = self._rule_widget._rules.get(rule_id)
        if not rule:
            return
        
        # 获取当前选择的区域
        selections = self._picker.get_selections()
        current_page_num = self._current_page + 1
        
        # 确保 page_regions 存在
        if "page_regions" not in rule:
            rule["page_regions"] = {}
        
        # 更新当前页面的区域
        if selections:
            # 有区域，更新
            rule["page_regions"][str(current_page_num)] = selections
            logger.info(f"[MainWindow] Updated rule {rule_id}, page {current_page_num}, regions: {len(selections)}")
        else:
            # 没有区域，删除当前页面的键
            if str(current_page_num) in rule["page_regions"]:
                del rule["page_regions"][str(current_page_num)]
                logger.info(f"[MainWindow] Cleared regions for rule {rule_id}, page {current_page_num}")
        
        # 同步更新到 rule_core
        if self._rule_core:
            for r in self._rule_core.rules:
                if r["rule_id"] == rule_id:
                    r["page_regions"] = rule["page_regions"].copy()
                    break
        
        # 刷新显示
        self._rule_widget._list.item(current_rule_index).setText(rule["rule_name"])
        logger.info(f"[MainWindow] Rule updated, page_regions now: {rule['page_regions']}")

    def _add_file(self):
        tr = lang_manager.tr
        files, _ = QFileDialog.getOpenFileNames(
            self, 
            tr("Select PDF Files"), 
            str(app_config.last_pdf_dir), 
            "PDF Files (*.pdf)"
        )
        if files:
            first_file = Path(files[0])
            app_config.set_last_pdf_dir(first_file.parent)
            for f in files:
                path = Path(f)
                if path not in self._pdf_files:
                    self._pdf_files.append(path)
                    self._add_file_to_list(path)
            if self._pdf_files:
                self._load_pdf(0)
    
    def _add_folder(self):
        tr = lang_manager.tr
        folder = QFileDialog.getExistingDirectory(
            self, 
            tr("Select Folder"), 
            str(app_config.last_pdf_dir)
        )
        if folder:
            folder_path = Path(folder)
            app_config.set_last_pdf_dir(folder_path)
            for pdf_path in folder_path.glob("*.pdf"):
                if pdf_path not in self._pdf_files:
                    self._pdf_files.append(pdf_path)
                    self._add_file_to_list(pdf_path)
            if self._pdf_files:
                self._load_pdf(0)
    
    def _add_file_to_list(self, path: Path):
        from PyQt6.QtWidgets import QListWidgetItem
        item = QListWidgetItem()
        item.setData(0, path.name)  # 存储原始文件名
        self._update_list_item_text(item, path)
        self._pdf_list.addItem(item)
    
    def _update_list_item_text(self, item, path: Path):
        tr = lang_manager.tr
        original_name = path.name
        absolute_path_str = str(path.resolve())
        
        if absolute_path_str in self._masked_files:
            display_text = f"{original_name} ({tr('已脱敏')})"
        else:
            display_text = original_name
        item.setText(display_text)
    
    def _refresh_file_list(self):
        for i in range(self._pdf_list.count()):
            item = self._pdf_list.item(i)
            path = self._pdf_files[i]
            self._update_list_item_text(item, path)

    def _remove_file(self):
        current_row = self._pdf_list.currentRow()
        if current_row >= 0:
            self._pdf_files.pop(current_row)
            self._pdf_list.takeItem(current_row)
            if self._pdf_files:
                if current_row < len(self._pdf_files):
                    self._load_pdf(current_row)
                else:
                    self._load_pdf(0)
            else:
                if self._current_pdf:
                    self._current_pdf.close()
                    self._current_pdf = None
                self._current_page = 0
                self._picker.clear_selections()
                self._page_label.setText("Page: 0 / 0")

    def _update_mosaic_limits(self):
        width_limit = self._ui_elements['mosaic_width_spin'].value()
        height_limit = self._ui_elements['mosaic_height_spin'].value()
        self._picker.set_mosaic_limits(width_limit, height_limit)

    def _load_pdf(self, index):
        tr = lang_manager.tr
        if 0 <= index < len(self._pdf_files):
            if self._current_pdf:
                self._current_pdf.close()
            self._current_pdf = PDFCore(self._pdf_files[index])
            ok, err = self._current_pdf.load()
            if ok:
                self._current_page = 0
                self._render_page()
            else:
                QMessageBox.warning(self, tr("Error"), f"{tr('Failed to load PDF')}: {err}")

    def _prev_page(self):
        if self._current_pdf and self._current_page > 0:
            self._current_page -= 1
            self._picker.clear_selections()
            self._render_page()

    def _next_page(self):
        if self._current_pdf and self._current_page < self._current_pdf.page_count - 1:
            self._current_page += 1
            self._picker.clear_selections()
            self._render_page()

    def _render_page(self):
        if self._current_pdf and 0 <= self._current_page < self._current_pdf.page_count:
            img = self._current_pdf.render_page_to_image(self._current_page)
            w, h = self._current_pdf.get_page_size(self._current_page)
            page = self._current_pdf.doc[self._current_page]
            self._picker.set_page_image(img, w, h, page)
            tr = lang_manager.tr
            self._page_label.setText(f"{tr('Page')}: {self._current_page + 1} / {self._current_pdf.page_count}")
            
            # 加载当前规则在该页面的选择区域
            self._load_selections_from_current_rule()
    
    def _load_selections_from_current_rule(self):
        """从当前规则加载该页面的选择区域"""
        import logging
        logger = logging.getLogger("pdf_masker")
        
        current_rule_index = self._rule_widget._list.currentRow()
        if current_rule_index < 0:
            self._picker.clear_selections()
            return
        
        rule_id = list(self._rule_widget._rules.keys())[current_rule_index]
        rule = self._rule_widget._rules.get(rule_id)
        if not rule:
            self._picker.clear_selections()
            return
        
        current_page_num = self._current_page + 1
        page_regions = rule.get("page_regions", {})
        if str(current_page_num) in page_regions:
            regions = page_regions[str(current_page_num)]
            # 临时断开信号，避免触发自动更新（因为我们是在加载）
            try:
                self._picker.selections_changed.disconnect(self._on_selections_changed)
                self._picker.set_selections(regions)
                logger.info(f"[MainWindow] Loaded {len(regions)} regions for page {current_page_num} from rule {rule_id}")
            finally:
                self._picker.selections_changed.connect(self._on_selections_changed)
        else:
            # 该页面在规则中没有区域，清除选择
            try:
                self._picker.selections_changed.disconnect(self._on_selections_changed)
                self._picker.clear_selections()
            finally:
                self._picker.selections_changed.connect(self._on_selections_changed)

    def _add_rule(self):
        tr = lang_manager.tr
        import logging
        logger = logging.getLogger("pdf_masker")
        
        current_page_num = self._current_page + 1
        regions = self._picker.get_selections()
        logger.info(f"[MainWindow] Adding rule - Current page: {current_page_num}, Selected regions: {regions}")
        
        from ui.dialogs.rule_editor_dialog import RuleEditorDialog
        
        dialog = RuleEditorDialog(
            parent=self,
            default_page=current_page_num,
            default_regions=regions
        )
        dialog.rule_saved.connect(self._on_new_rule_from_dialog)
        dialog.exec()
    
    def _edit_rule(self):
        tr = lang_manager.tr
        import logging
        logger = logging.getLogger("pdf_masker")
        
        current_row = self._rule_widget._list.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, tr("Warning"), tr("Please select a rule first"))
            return
        
        rule_id = list(self._rule_widget._rules.keys())[current_row]
        rule = self._rule_widget._rules.get(rule_id)
        if not rule:
            return
        
        current_page_num = self._current_page + 1
        regions = self._picker.get_selections()
        logger.info(f"[MainWindow] Editing rule - Current page: {current_page_num}, Selected regions: {regions}")
        
        from ui.dialogs.rule_editor_dialog import RuleEditorDialog
        
        dialog = RuleEditorDialog(
            rule=rule,
            parent=self,
            default_page=current_page_num,
            default_regions=regions
        )
        dialog.rule_saved.connect(self._on_rule_updated_from_dialog)
        dialog.exec()

    def _parse_page_ranges(self, page_range_text: str, current_page: int) -> List[int]:
        if not page_range_text.strip():
            return [current_page]
        
        pages = []
        parts = page_range_text.split(',')
        for part in parts:
            part = part.strip()
            if '-' in part:
                try:
                    start, end = part.split('-')
                    start = int(start.strip())
                    end = int(end.strip())
                    pages.extend(range(start, end + 1))
                except:
                    pass
            else:
                try:
                    pages.append(int(part))
                except:
                    pass
        
        return sorted(list(set(pages))) if pages else [current_page]

    def _delete_rule(self):
        idx = self._rule_widget._list.currentRow()
        if idx >= 0:
            rules = self._rule_widget.get_rules()
            if idx < len(rules):
                rule_id = rules[idx]["rule_id"]
                self._rule_core.delete_rule(rule_id)
                # 直接从 rule_widget 中删除
                if hasattr(self._rule_widget, '_rules'):
                    rule_widget = self._rule_widget
                    rule_widget._rules.pop(rule_id)
                    rule_widget._list.takeItem(idx)

    def _on_rule_selected(self, rule):
        """当选中规则时，加载该规则在当前页面的选择区域"""
        import logging
        logger = logging.getLogger("pdf_masker")
        logger.info(f"[MainWindow] Rule selected: {rule}")
        self._load_selections_from_current_rule()
    
    def _on_new_rule_from_dialog(self, rule_data):
        tr = lang_manager.tr
        import logging
        logger = logging.getLogger("pdf_masker")
        try:
            logger.info(f"[MainWindow] Rule saved from dialog: {rule_data}")
            
            # 直接构建完整的规则字典（不需要调用 create_rule）
            rule = {
                "rule_id": self._rule_core.generate_rule_id(),
                "rule_name": rule_data["rule_name"],
                "mask_type": rule_data.get("mask_type", "block"),
                "mosaic_size": rule_data.get("mosaic_size", 15),
                "blur_strength": rule_data.get("blur_strength", 5),
                "use_ocr": rule_data.get("use_ocr", False),
                "use_prefix_mask": rule_data.get("use_prefix_mask", False),
                "match_prefixes": rule_data.get("match_prefixes", []),
                "mask_length": rule_data.get("mask_length", 0),
                "use_regex_mask": rule_data.get("use_regex_mask", False),
                "regex_patterns": rule_data.get("regex_patterns", []),
                "page_regions": rule_data.get("page_regions", {}),
                # 保持兼容性
                "match_prefix": "",
                "regex_pattern": ""
            }
            
            logger.info(f"[MainWindow] Final rule built: {rule}")
            
            # 添加到 rule_core 的规则列表
            self._rule_core.rules.append(rule)
            
            # 添加到 rule_widget
            logger.info(f"[MainWindow] Adding to rule_widget...")
            self._rule_widget.add_rule(rule)
            
            # 清空选择
            logger.info(f"[MainWindow] Clearing picker selections...")
            self._picker.clear_selections()
            
            logger.info(f"[MainWindow] Done!")
        except Exception as e:
            logger.error(f"[MainWindow] Error: {e}", exc_info=True)
            import traceback
            traceback.print_exc()
    
    def _on_rule_updated_from_dialog(self, rule_data):
        tr = lang_manager.tr
        import logging
        logger = logging.getLogger("pdf_masker")
        try:
            logger.info(f"[MainWindow] Rule updated from dialog: {rule_data}")
            
            rule_id = rule_data.get("rule_id")
            if not rule_id or rule_id not in self._rule_widget._rules:
                return
            
            # 更新 UI 层的规则
            self._rule_widget._rules[rule_id].update(rule_data)
            
            # 更新 rule_core 中的规则
            if self._rule_core:
                # 找到并更新规则
                for i, rule in enumerate(self._rule_core.rules):
                    if rule["rule_id"] == rule_id:
                        self._rule_core.rules[i].update(rule_data)
                        break
            
            # 更新列表显示
            current_row = self._rule_widget._list.currentRow()
            if current_row >= 0:
                self._rule_widget._list.item(current_row).setText(rule_data["rule_name"])
            
            # 发送规则改变信号
            self._rule_widget.rule_changed.emit(self._rule_widget._rules[rule_id])
            
            # 清空选择
            logger.info(f"[MainWindow] Clearing picker selections...")
            self._picker.clear_selections()
            
            logger.info(f"[MainWindow] Done!")
        except Exception as e:
            logger.error(f"[MainWindow] Error: {e}", exc_info=True)
            import traceback
            traceback.print_exc()

    def _import_rule(self):
        tr = lang_manager.tr
        file, _ = QFileDialog.getOpenFileName(
            self, 
            tr("Import Rule"), 
            str(app_config.last_rule_dir), 
            "Rule Files (*.maskrule)"
        )
        if file:
            file_path = Path(file)
            app_config.set_last_rule_dir(file_path.parent)
            ok, err = self._rule_core.import_rule(file_path)
            if ok:
                # 从 rule_core 获取最后一个规则添加到 widget
                if self._rule_core.rules:
                    new_rule = self._rule_core.rules[-1]
                    self._rule_widget.add_rule(new_rule)
                    QMessageBox.information(self, tr("Success"), tr("Rule imported successfully"))
            else:
                QMessageBox.warning(self, tr("Error"), f"{tr('Failed to import rule')}: {err}")

    def _export_rule(self):
        tr = lang_manager.tr
        idx = self._rule_widget._list.currentRow()
        if idx < 0:
            QMessageBox.warning(self, tr("Warning"), tr("Please select a rule to export"))
            return
        
        rules = self._rule_widget.get_rules()
        if not rules or idx >= len(rules):
            return
        
        rule = rules[idx]
        default_filename = f"{rule['rule_name']}.maskrule"
        default_path = app_config.last_rule_dir / default_filename
        
        file, _ = QFileDialog.getSaveFileName(
            self, 
            tr("Export Rule"), 
            str(default_path), 
            "Rule Files (*.maskrule)"
        )
        if file:
            file_path = Path(file)
            app_config.set_last_rule_dir(file_path.parent)
            ok, err = self._rule_core.export_rule(rule["rule_id"], file_path)
            if ok:
                QMessageBox.information(self, tr("Success"), tr("Rule exported successfully"))
            else:
                QMessageBox.warning(self, tr("Error"), f"{tr('Failed to export rule')}: {err}")

    def _open_output_dir(self):
        import os
        import subprocess
        if os.name == 'nt':
            os.startfile(str(OUTPUTS_DIR))
        else:
            subprocess.Popen(['xdg-open', str(OUTPUTS_DIR)])

    def _set_language(self, lang: str):
        lang_manager.set_language(lang)
        app_config.set_language(lang)

    def _start_masking(self, files_to_process):
        tr = lang_manager.tr
        if not files_to_process:
            QMessageBox.warning(self, tr("Warning"), tr("No PDF files to process"))
            return
        
        rules = self._rule_widget.get_rules()
        if not rules:
            QMessageBox.warning(self, tr("Warning"), tr("No rules created"))
            return
        
        # 检查是否选择了规则
        current_rule_index = self._rule_widget._list.currentRow()
        if current_rule_index < 0:
            QMessageBox.warning(self, tr("Warning"), tr("Please select a rule before masking"))
            return
        
        self._ui_elements['start_current_btn'].setEnabled(False)
        self._ui_elements['start_all_btn'].setEnabled(False)
        self._ui_elements['stop_btn'].setEnabled(True)
        
        custom_filename = self._title_input.text().strip()
        self._task_thread = MaskTaskThread(files_to_process, rules, OUTPUTS_DIR, custom_filename)
        self._task_thread.progress.connect(self._on_progress)
        self._task_thread.finished.connect(self._on_finished)
        self._task_thread.error.connect(self._on_error)
        self._task_thread.start()
    
    def _start_masking_current(self):
        current_tab = self._file_tab_widget.currentIndex()
        if current_tab == 0:  # 待处理选项卡
            current_idx = self._pdf_list.currentRow()
            if current_idx >= 0 and current_idx < len(self._pdf_files):
                self._start_masking([self._pdf_files[current_idx]])
            else:
                tr = lang_manager.tr
                QMessageBox.warning(self, tr("Warning"), tr("Please select a PDF file first"))
        elif current_tab == 1:  # 已处理选项卡
            current_idx = self._processed_list.currentRow()
            if current_idx >= 0 and current_idx < len(self._processed_files):
                self._start_masking([self._processed_files[current_idx]])
            else:
                tr = lang_manager.tr
                QMessageBox.warning(self, tr("Warning"), tr("Please select a processed file first"))
    
    def _start_masking_all(self):
        current_tab = self._file_tab_widget.currentIndex()
        if current_tab == 0:  # 待处理选项卡
            self._start_masking(self._pdf_files)
        elif current_tab == 1:  # 已处理选项卡
            if not self._processed_files:
                tr = lang_manager.tr
                QMessageBox.warning(self, tr("Warning"), tr("No processed files to mask"))
                return
            self._start_masking(self._processed_files)
    
    def _stop_masking(self):
        if self._task_thread:
            self._task_thread.stop()

    def _on_progress(self, current, total):
        self._progress.setValue(int(current / total * 100))

    def _on_finished(self, success_files: list):
        tr = lang_manager.tr
        # 只标记成功处理的文件为已脱敏
        for path in success_files:
            absolute_path_str = str(path.resolve())
            self._masked_files.add(absolute_path_str)
        # 刷新列表显示
        self._refresh_file_list()
        # 刷新已处理文件列表
        self._refresh_processed_list()
        self._ui_elements['start_current_btn'].setEnabled(True)
        self._ui_elements['start_all_btn'].setEnabled(True)
        self._ui_elements['stop_btn'].setEnabled(False)
        QMessageBox.information(self, tr("Finished"), tr("Masking completed"))
    
    def _refresh_processed_list(self):
        self._processed_files.clear()
        self._processed_list.clear()
        
        outputs_path = Path(OUTPUTS_DIR)
        if outputs_path.exists():
            # 查找所有 PDF 文件（不再限于 _masked.pdf）
            for pdf_file in sorted(outputs_path.glob("*.pdf")):
                self._processed_files.append(pdf_file)
                item = QListWidgetItem(pdf_file.name)
                self._processed_list.addItem(item)
    
    def _on_processed_pdf_selected(self, index):
        if 0 <= index < len(self._processed_files):
            processed_file = self._processed_files[index]
            tr = lang_manager.tr
            if self._current_pdf:
                self._current_pdf.close()
            self._current_pdf = PDFCore(processed_file)
            ok, err = self._current_pdf.load()
            if ok:
                self._current_page = 0
                self._render_page()
            else:
                QMessageBox.warning(self, tr("Error"), f"{tr('Failed to load PDF')}: {err}")
    
    def _open_processed_file(self):
        outputs_path = Path(OUTPUTS_DIR)
        if outputs_path.exists():
            try:
                import subprocess
                subprocess.Popen(['explorer', str(outputs_path)])
            except Exception as e:
                tr = lang_manager.tr
                QMessageBox.warning(self, tr("Error"), f"{tr('Failed to open directory')}: {e}")
        else:
            tr = lang_manager.tr
            QMessageBox.warning(self, tr("Warning"), tr("Output directory does not exist"))

    def _on_error(self, msg):
        tr = lang_manager.tr
        QMessageBox.warning(self, tr("Error"), msg)

    def closeEvent(self, event):
        if self._task_thread and self._task_thread.isRunning():
            self._task_thread.stop()
            self._task_thread.wait()
        if self._current_pdf:
            self._current_pdf.close()
        self._save_rules_on_close()  # 关闭时保存规则
        super().closeEvent(event)
    
    def _load_saved_rules(self):
        """加载上次保存的规则"""
        import logging
        logger = logging.getLogger("pdf_masker")
        ok, err = self._rule_core.load_rules_from_file()
        if ok:
            # 将加载的规则添加到 rule_widget
            for rule in self._rule_core.rules:
                self._rule_widget.add_rule(rule)
            logger.info(f"[MainWindow] Loaded {len(self._rule_core.rules)} saved rules")
        else:
            logger.warning(f"[MainWindow] Failed to load saved rules: {err}")
    
    def _save_rules_on_close(self):
        """程序关闭时保存规则"""
        import logging
        logger = logging.getLogger("pdf_masker")
        ok, err = self._rule_core.save_rules()
        if ok:
            logger.info(f"[MainWindow] Saved {len(self._rule_core.rules)} rules on close")
        else:
            logger.warning(f"[MainWindow] Failed to save rules on close: {err}")
