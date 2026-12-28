from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
                              QComboBox, QSpinBox, QCheckBox, QPushButton, QListWidget,
                              QListWidgetItem, QFrame, QScrollArea, QWidget, QMessageBox)
from PyQt6.QtCore import pyqtSignal
from typing import Dict, List, Optional
from ui.i18n.lang_manager import lang_manager


class RuleEditorDialog(QDialog):
    rule_saved = pyqtSignal(object)
    
    def __init__(self, rule: Optional[Dict] = None, parent=None, 
                 default_page: int = 1, default_regions: List[Dict] = None):
        super().__init__(parent)
        self._rule = rule
        self._is_edit_mode = rule is not None
        self._default_page = default_page
        self._default_regions = default_regions if default_regions else []
        self._setup_ui()
        self._connect_signals()
        if rule:
            self._load_rule(rule)
        else:
            # 设置默认页面范围
            self._page_range.setText(str(default_page))
    
    def _setup_ui(self):
        self.setWindowTitle(lang_manager.tr("Edit Rule") if self._is_edit_mode else lang_manager.tr("Create Rule"))
        self.setMinimumWidth(500)
        
        layout = QVBoxLayout(self)
        
        # 规则名称
        self._name_label = QLabel()
        self._name_edit = QLineEdit()
        layout.addWidget(self._name_label)
        layout.addWidget(self._name_edit)
        
        # 脱敏类型
        self._type_label = QLabel()
        self._type_combo = QComboBox()
        self._type_combo.addItems(["block", "blur", "mosaic"])
        layout.addWidget(self._type_label)
        layout.addWidget(self._type_combo)
        
        # 页面范围
        self._page_range_label = QLabel()
        self._page_range = QLineEdit()
        layout.addWidget(self._page_range_label)
        layout.addWidget(self._page_range)
        
        # 获取当前选择区域按钮
        get_regions_btn_layout = QHBoxLayout()
        self._get_regions_btn = QPushButton()
        get_regions_btn_layout.addStretch()
        get_regions_btn_layout.addWidget(self._get_regions_btn)
        layout.addLayout(get_regions_btn_layout)
        
        # 显示当前区域信息
        self._regions_info_label = QLabel()
        self._regions_info_label.setWordWrap(True)
        layout.addWidget(self._regions_info_label)
        
        # 分割线
        line1 = QFrame()
        line1.setFrameShape(QFrame.Shape.HLine)
        layout.addWidget(line1)
        
        # 前缀部分
        self._use_prefix = QCheckBox()
        layout.addWidget(self._use_prefix)
        
        # 多前缀列表
        prefix_container = QWidget()
        prefix_layout = QVBoxLayout(prefix_container)
        prefix_layout.setContentsMargins(0, 0, 0, 0)
        
        self._prefix_list_label = QLabel()
        prefix_layout.addWidget(self._prefix_list_label)
        
        prefix_list_container = QHBoxLayout()
        self._prefix_list = QListWidget()
        prefix_list_container.addWidget(self._prefix_list, stretch=1)
        
        prefix_buttons = QVBoxLayout()
        self._add_prefix_btn = QPushButton("+")
        self._remove_prefix_btn = QPushButton("-")
        prefix_buttons.addWidget(self._add_prefix_btn)
        prefix_buttons.addWidget(self._remove_prefix_btn)
        prefix_list_container.addLayout(prefix_buttons)
        prefix_layout.addLayout(prefix_list_container)
        
        self._prefix_input_label = QLabel()
        self._prefix_input = QLineEdit()
        prefix_layout.addWidget(self._prefix_input_label)
        prefix_layout.addWidget(self._prefix_input)
        
        # 脱敏长度
        self._mask_length_label = QLabel()
        self._mask_len = QSpinBox()
        self._mask_len.setRange(0, 999)
        prefix_layout.addWidget(self._mask_length_label)
        prefix_layout.addWidget(self._mask_len)
        
        layout.addWidget(prefix_container)
        
        # 分割线
        line2 = QFrame()
        line2.setFrameShape(QFrame.Shape.HLine)
        layout.addWidget(line2)
        
        # 正则部分
        self._use_regex = QCheckBox()
        layout.addWidget(self._use_regex)
        
        # 多正则列表
        regex_container = QWidget()
        regex_layout = QVBoxLayout(regex_container)
        regex_layout.setContentsMargins(0, 0, 0, 0)
        
        self._regex_list_label = QLabel()
        regex_layout.addWidget(self._regex_list_label)
        
        regex_list_container = QHBoxLayout()
        self._regex_list = QListWidget()
        regex_list_container.addWidget(self._regex_list, stretch=1)
        
        regex_buttons = QVBoxLayout()
        self._add_regex_btn = QPushButton("+")
        self._remove_regex_btn = QPushButton("-")
        regex_buttons.addWidget(self._add_regex_btn)
        regex_buttons.addWidget(self._remove_regex_btn)
        regex_list_container.addLayout(regex_buttons)
        regex_layout.addLayout(regex_list_container)
        
        self._regex_input_label = QLabel()
        self._regex_input = QLineEdit()
        regex_layout.addWidget(self._regex_input_label)
        regex_layout.addWidget(self._regex_input)
        
        layout.addWidget(regex_container)
        
        # 分割线
        line3 = QFrame()
        line3.setFrameShape(QFrame.Shape.HLine)
        layout.addWidget(line3)
        
        # 图像参数
        self._mosaic_size_label = QLabel()
        self._mosaic_size = QSpinBox()
        self._mosaic_size.setRange(1, 50)
        self._mosaic_size.setValue(15)
        layout.addWidget(self._mosaic_size_label)
        layout.addWidget(self._mosaic_size)
        
        self._blur_strength_label = QLabel()
        self._blur_strength = QSpinBox()
        self._blur_strength.setRange(1, 20)
        self._blur_strength.setValue(5)
        layout.addWidget(self._blur_strength_label)
        layout.addWidget(self._blur_strength)
        
        self._use_ocr = QCheckBox()
        layout.addWidget(self._use_ocr)
        
        # 按钮
        btn_layout = QHBoxLayout()
        self._save_btn = QPushButton()
        self._cancel_btn = QPushButton()
        btn_layout.addWidget(self._save_btn)
        btn_layout.addWidget(self._cancel_btn)
        layout.addLayout(btn_layout)
        
        self._retranslate_ui()
        self._update_visibility()
    
    def _retranslate_ui(self):
        tr = lang_manager.tr
        
        if self._is_edit_mode:
            self.setWindowTitle(tr("Edit Rule"))
        else:
            self.setWindowTitle(tr("Create Rule"))
        
        self._name_label.setText(tr("Rule Name"))
        self._type_label.setText(tr("Mask Type"))
        self._page_range_label.setText(tr("Page Range"))
        self._get_regions_btn.setText(tr("Get Current Selections"))
        self._update_regions_info()
        self._use_prefix.setText(tr("Use Prefix Mask"))
        self._prefix_list_label.setText(tr("Prefix List"))
        self._prefix_input_label.setText(tr("Add Prefix"))
        self._mask_length_label.setText(tr("Mask Length"))
        self._use_regex.setText(tr("Use Regex Mask"))
        self._regex_list_label.setText(tr("Regex List"))
        self._regex_input_label.setText(tr("Add Regex Pattern"))
        self._mosaic_size_label.setText(tr("Mosaic Size"))
        self._blur_strength_label.setText(tr("Blur Strength"))
        self._use_ocr.setText(tr("Use OCR"))
        self._save_btn.setText(tr("Save"))
        self._cancel_btn.setText(tr("Cancel"))
    
    def _connect_signals(self):
        lang_manager.language_changed.connect(self._retranslate_ui)
        
        self._use_prefix.stateChanged.connect(self._update_visibility)
        self._use_regex.stateChanged.connect(self._update_visibility)
        
        self._add_prefix_btn.clicked.connect(self._add_prefix)
        self._remove_prefix_btn.clicked.connect(self._remove_prefix)
        self._prefix_input.returnPressed.connect(self._add_prefix)
        
        self._add_regex_btn.clicked.connect(self._add_regex)
        self._remove_regex_btn.clicked.connect(self._remove_regex)
        self._regex_input.returnPressed.connect(self._add_regex)
        
        self._get_regions_btn.clicked.connect(self._get_current_selections)
        
        self._save_btn.clicked.connect(self._on_save)
        self._cancel_btn.clicked.connect(self.reject)
    
    def _update_regions_info(self):
        tr = lang_manager.tr
        if self._default_regions:
            self._regions_info_label.setText(tr("Regions: %1").replace("%1", str(len(self._default_regions))))
        else:
            self._regions_info_label.setText(tr("Regions: None"))
    
    def _get_current_selections(self):
        tr = lang_manager.tr
        import logging
        logger = logging.getLogger("pdf_masker")
        
        # 从父窗口获取当前选择
        parent = self.parent()
        if parent and hasattr(parent, '_picker'):
            self._default_regions = parent._picker.get_selections()
            logger.info(f"[RuleEditor] Got current selections: {self._default_regions}")
            self._update_regions_info()
            if self._default_regions:
                QMessageBox.information(self, tr("Success"), tr("Got %1 region(s)").replace("%1", str(len(self._default_regions))))
        else:
            logger.warning(f"[RuleEditor] Cannot get parent picker")
            QMessageBox.warning(self, tr("Warning"), tr("Cannot get current selections"))
    
    def _update_visibility(self):
        prefix_enabled = self._use_prefix.isChecked()
        regex_enabled = self._use_regex.isChecked()
        
        for child in self._prefix_list.parent().children():
            if isinstance(child, QWidget):
                child.setVisible(prefix_enabled)
        self._prefix_list_label.setVisible(prefix_enabled)
        self._prefix_input_label.setVisible(prefix_enabled)
        self._prefix_input.setVisible(prefix_enabled)
        self._mask_length_label.setVisible(prefix_enabled)
        self._mask_len.setVisible(prefix_enabled)
        
        for child in self._regex_list.parent().children():
            if isinstance(child, QWidget):
                child.setVisible(regex_enabled)
        self._regex_list_label.setVisible(regex_enabled)
        self._regex_input_label.setVisible(regex_enabled)
        self._regex_input.setVisible(regex_enabled)
    
    def _add_prefix(self):
        prefix = self._prefix_input.text().strip()
        if prefix:
            # 检查是否已存在
            for i in range(self._prefix_list.count()):
                if self._prefix_list.item(i).text() == prefix:
                    QMessageBox.warning(self, lang_manager.tr("Warning"), 
                                       lang_manager.tr("Prefix already exists"))
                    return
            self._prefix_list.addItem(prefix)
            self._prefix_input.clear()
    
    def _remove_prefix(self):
        current_item = self._prefix_list.currentItem()
        if current_item:
            row = self._prefix_list.row(current_item)
            self._prefix_list.takeItem(row)
    
    def _add_regex(self):
        pattern = self._regex_input.text().strip()
        if pattern:
            # 检查是否已存在
            for i in range(self._regex_list.count()):
                if self._regex_list.item(i).text() == pattern:
                    QMessageBox.warning(self, lang_manager.tr("Warning"), 
                                       lang_manager.tr("Pattern already exists"))
                    return
            self._regex_list.addItem(pattern)
            self._regex_input.clear()
    
    def _remove_regex(self):
        current_item = self._regex_list.currentItem()
        if current_item:
            row = self._regex_list.row(current_item)
            self._regex_list.takeItem(row)
    
    def _load_rule(self, rule: Dict):
        self._name_edit.setText(rule.get("rule_name", ""))
        
        mask_type = rule.get("mask_type", "block")
        idx = self._type_combo.findText(mask_type)
        if idx >= 0:
            self._type_combo.setCurrentIndex(idx)
        
        # 加载页面范围 - 获取第一个键
        page_regions = rule.get("page_regions", {})
        if page_regions:
            first_key = list(page_regions.keys())[0]
            self._page_range.setText(first_key)
        
        # 多前缀
        prefixes = self._get_prefixes_from_rule(rule)
        use_prefix = len(prefixes) > 0
        self._use_prefix.setChecked(use_prefix)
        
        for prefix in prefixes:
            self._prefix_list.addItem(prefix)
        
        self._mask_len.setValue(rule.get("mask_length", 0))
        
        # 多正则
        patterns = self._get_regex_patterns_from_rule(rule)
        use_regex = len(patterns) > 0
        self._use_regex.setChecked(use_regex)
        
        for pattern in patterns:
            self._regex_list.addItem(pattern)
        
        self._mosaic_size.setValue(rule.get("mosaic_size", 15))
        self._blur_strength.setValue(rule.get("blur_strength", 5))
        self._use_ocr.setChecked(rule.get("use_ocr", False))
    
    def _get_prefixes_from_rule(self, rule: Dict) -> List[str]:
        prefixes = []
        if "match_prefixes" in rule and rule["match_prefixes"]:
            prefixes.extend(rule["match_prefixes"])
        elif "match_prefix" in rule and rule["match_prefix"]:
            prefixes.append(rule["match_prefix"])
        return [p for p in prefixes if p.strip()]
    
    def _get_regex_patterns_from_rule(self, rule: Dict) -> List[str]:
        patterns = []
        if "regex_patterns" in rule and rule["regex_patterns"]:
            patterns.extend(rule["regex_patterns"])
        elif "regex_pattern" in rule and rule["regex_pattern"]:
            patterns.append(rule["regex_pattern"])
        return [p for p in patterns if p.strip()]
    
    def _on_save(self):
        name = self._name_edit.text().strip()
        if not name:
            QMessageBox.warning(self, lang_manager.tr("Warning"), 
                               lang_manager.tr("Please enter a rule name"))
            return
        
        page_range = self._page_range.text().strip()
        if not page_range:
            page_range = "1"
        
        prefixes = []
        if self._use_prefix.isChecked():
            for i in range(self._prefix_list.count()):
                prefixes.append(self._prefix_list.item(i).text())
        
        patterns = []
        if self._use_regex.isChecked():
            for i in range(self._regex_list.count()):
                patterns.append(self._regex_list.item(i).text())
        
        import logging
        logger = logging.getLogger("pdf_masker")
        
        # 如果没有区域，尝试获取当前选择一次
        if not self._default_regions:
            parent = self.parent()
            if parent and hasattr(parent, '_picker'):
                self._default_regions = parent._picker.get_selections()
                logger.info(f"[RuleEditor] Got selections on save: {self._default_regions}")
        
        # 使用默认区域（如果有的话），否则为空区域
        regions = self._default_regions if self._default_regions else []
        logger.info(f"[RuleEditor] Saving rule, regions: {regions}, page_range: {page_range}")
        
        # 解析页面范围并为每个页面设置区域
        page_regions = {}
        
        # 先尝试解析页面范围
        pages = []
        parts = page_range.split(',')
        for part in parts:
            part = part.strip()
            if '-' in part:
                try:
                    start, end = part.split('-')
                    start = int(start.strip())
                    end = int(end.strip())
                    pages.extend(range(start, end + 1))
                except Exception as e:
                    logger.warning(f"[RuleEditor] Failed to parse page range part '{part}': {e}")
                    pass
            else:
                try:
                    pages.append(int(part))
                except Exception as e:
                    logger.warning(f"[RuleEditor] Failed to parse page number '{part}': {e}")
                    pass
        
        if not pages:  # 如果解析失败，默认当前页面
            pages = [self._default_page]
        
        # 如果是编辑模式
        if self._is_edit_mode and self._rule:
            existing_regions = self._rule.get("page_regions", {})
            logger.info(f"[RuleEditor] Edit mode, existing page_regions: {existing_regions}")
            
            # 如果有新区域，使用新区域
            if regions:
                for page_num in pages:
                    page_regions[str(page_num)] = regions.copy()
                logger.info(f"[RuleEditor] Edit mode with new regions, page_regions: {page_regions}")
            else:
                # 没有新区域时，保留原有的区域配置，但应用新的页面范围
                # 获取原有的区域（从第一个页面或默认空区域）
                first_existing_page = next(iter(existing_regions.keys()), None)
                if first_existing_page:
                    existing_page_regions = existing_regions[first_existing_page]
                    for page_num in pages:
                        page_regions[str(page_num)] = existing_page_regions.copy()
                else:
                    # 如果没有任何现有区域，使用空区域
                    for page_num in pages:
                        page_regions[str(page_num)] = []
                logger.info(f"[RuleEditor] Edit mode, applying new page range with existing regions: {page_regions}")
        else:
            # 新建规则模式
            for page_num in pages:
                page_regions[str(page_num)] = regions.copy()
            logger.info(f"[RuleEditor] New rule mode, page_regions: {page_regions}")
        
        logger.info(f"[RuleEditor] Final page_regions: {page_regions}")
        
        rule_data = {
            "rule_name": name,
            "mask_type": self._type_combo.currentText(),
            "page_regions": page_regions,
            "use_prefix_mask": self._use_prefix.isChecked(),
            "match_prefixes": prefixes,
            "mask_length": self._mask_len.value(),
            "use_regex_mask": self._use_regex.isChecked(),
            "regex_patterns": patterns,
            "mosaic_size": self._mosaic_size.value(),
            "blur_strength": self._blur_strength.value(),
            "use_ocr": self._use_ocr.isChecked()
        }
        
        if self._is_edit_mode:
            # 更新现有规则
            if self._rule:
                rule_data["rule_id"] = self._rule["rule_id"]
        
        self.rule_saved.emit(rule_data)
        self.accept()
