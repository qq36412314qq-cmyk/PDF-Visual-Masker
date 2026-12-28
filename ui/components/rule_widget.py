from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QListWidget,
                              QPushButton, QMenu)
from PyQt6.QtCore import pyqtSignal, Qt
from typing import Dict, Optional, List
from ui.i18n.lang_manager import lang_manager
from ui.dialogs.rule_editor_dialog import RuleEditorDialog


class RuleWidget(QWidget):
    rule_selected = pyqtSignal(object)
    rule_changed = pyqtSignal(object)
    
    def __init__(self, rule_core=None, parent=None):
        super().__init__(parent)
        self._rules: Dict[str, Dict] = {}
        self._rule_core = rule_core
        self._setup_ui()
        self._connect_signals()
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        
        # 规则列表
        self._list = QListWidget()
        self._list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self._list.customContextMenuRequested.connect(self._on_context_menu)
        self._list.itemClicked.connect(self._on_rule_clicked)
        layout.addWidget(self._list)
        
        # 操作按钮
        btn_layout = QHBoxLayout()
        self._add_btn = QPushButton()
        self._edit_btn = QPushButton()
        self._delete_btn = QPushButton()
        btn_layout.addWidget(self._add_btn)
        btn_layout.addWidget(self._edit_btn)
        btn_layout.addWidget(self._delete_btn)
        layout.addLayout(btn_layout)
    
    def _connect_signals(self):
        lang_manager.language_changed.connect(self._on_language_changed)
        # 不在这里连接 _add_btn 和 _edit_btn，因为主窗口会处理（需要传入区域信息）
        self._delete_btn.clicked.connect(self._on_delete_rule)
        self._retranslate_ui()
    
    def _retranslate_ui(self):
        tr = lang_manager.tr
        
        self._add_btn.setText(tr("Add Rule"))
        self._edit_btn.setText(tr("Edit"))
        self._delete_btn.setText(tr("Delete"))
    
    def _on_language_changed(self):
        self._retranslate_ui()
    
    def _on_context_menu(self, pos):
        item = self._list.itemAt(pos)
        if item:
            menu = QMenu(self)
            
            edit_action = menu.addAction(lang_manager.tr("Edit"))
            delete_action = menu.addAction(lang_manager.tr("Delete"))
            
            action = menu.exec(self._list.mapToGlobal(pos))
            if action == edit_action:
                self._on_edit_rule()
            elif action == delete_action:
                self._on_delete_rule()
    
    def _on_add_rule(self):
        dialog = RuleEditorDialog(parent=self)
        dialog.rule_saved.connect(self._on_new_rule_saved)
        dialog.exec()
    
    def _on_edit_rule(self):
        current_row = self._list.currentRow()
        if current_row >= 0:
            rule_id = list(self._rules.keys())[current_row]
            rule = self._rules.get(rule_id)
            if rule:
                dialog = RuleEditorDialog(rule=rule, parent=self)
                dialog.rule_saved.connect(self._on_rule_updated)
                dialog.exec()
    
    def _on_delete_rule(self):
        current_row = self._list.currentRow()
        if current_row >= 0:
            rule_id = list(self._rules.keys())[current_row]
            self._rules.pop(rule_id)
            self._list.takeItem(current_row)
            
            # 同时从 rule_core 中删除
            if self._rule_core:
                self._rule_core.delete_rule(rule_id)
    
    def _on_new_rule_saved(self, rule_data):
        import logging
        logger = logging.getLogger("pdf_masker")
        logger.info(f"[RuleWidget] Saving new rule: {rule_data}")
        
        rule_params = rule_data.copy()
        rule_name = rule_params.pop("rule_name")
        mask_type = rule_params.pop("mask_type", "block")
        
        # 提取 page_regions，因为 rule_core.create_rule 也会设置
        page_regions = rule_params.pop("page_regions", {})
        
        rule = None
        if self._rule_core:
            rule = self._rule_core.create_rule(
                rule_name,
                mask_type,
                1,
                [],
                **rule_params
            )
        else:
            # 没有 rule_core 时使用简化方式
            from app.core.rule_core import RuleCore
            temp_core = RuleCore()
            rule = temp_core.create_rule(
                rule_name,
                mask_type,
                1,
                [],
                **rule_params
            )
        
        # 确保使用传入的 page_regions
        if page_regions:
            rule["page_regions"] = page_regions
            # 同时更新 rule_core 中的规则
            if self._rule_core and rule:
                self._rule_core.update_rule(rule["rule_id"], page_regions=page_regions)
        
        logger.info(f"[RuleWidget] Saved rule: {rule}")
        
        self._rules[rule["rule_id"]] = rule
        self._list.addItem(rule["rule_name"])
        self.rule_selected.emit(rule)
    
    def _on_rule_updated(self, rule_data):
        rule_id = rule_data.get("rule_id")
        if rule_id and rule_id in self._rules:
            # 更新 UI 层的规则
            self._rules[rule_id].update(rule_data)
            current_row = self._list.currentRow()
            if current_row >= 0:
                self._list.item(current_row).setText(rule_data["rule_name"])
            self.rule_changed.emit(self._rules[rule_id])
            
            # 同时更新 rule_core 中的规则（这是关键修复！）
            if self._rule_core:
                # 先复制 rule_data 并移除 rule_id，避免重复参数错误
                update_data = rule_data.copy()
                update_data.pop("rule_id", None)
                self._rule_core.update_rule(rule_id, **update_data)
    
    def add_rule(self, rule: Dict):
        self._rules[rule["rule_id"]] = rule
        self._list.addItem(rule["rule_name"])
        
        # 同时添加到 rule_core 中（如果还不存在）
        if self._rule_core:
            # 检查是否已存在
            existing_rule = self._rule_core.get_rule(rule["rule_id"])
            if not existing_rule:
                self._rule_core.rules.append(rule.copy())
    
    def _on_rule_clicked(self, item):
        idx = self._list.row(item)
        rule_id = list(self._rules.keys())[idx]
        rule = self._rules.get(rule_id)
        if rule:
            self.rule_selected.emit(rule)
    
    def update_rule_display(self, idx):
        if idx >= 0 and idx < self._list.count():
            rule_id = list(self._rules.keys())[idx]
            rule = self._rules.get(rule_id)
            if rule:
                self._list.item(idx).setText(f"{rule['rule_name']} ({len(rule.get('page_regions', {}))} pages)")
    
    def get_rules(self) -> List[Dict]:
        return list(self._rules.values())