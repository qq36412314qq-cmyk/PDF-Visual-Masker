from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QPushButton, 
    QLabel, QCheckBox, QMessageBox, QGroupBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from pathlib import Path
import os
from ui.i18n.lang_manager import lang_manager


class CleanDialog(QDialog):
    """清理对话框"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()
        self._retranslate_ui()
    
    def _setup_ui(self):
        self.setWindowTitle("清理")
        self.setMinimumWidth(400)
        self.setMinimumHeight(250)
        
        layout = QVBoxLayout(self)
        
        # 说明标签
        self._info_label = QLabel()
        self._info_label.setWordWrap(True)
        layout.addWidget(self._info_label)
        
        # 清理选项组
        self._clean_group = QGroupBox()
        clean_layout = QVBoxLayout(self._clean_group)
        
        self._logs_check = QCheckBox()
        self._pdf_check = QCheckBox()
        self._excel_check = QCheckBox()
        
        clean_layout.addWidget(self._logs_check)
        clean_layout.addWidget(self._pdf_check)
        clean_layout.addWidget(self._excel_check)
        
        layout.addWidget(self._clean_group)
        
        layout.addStretch()
        
        # 按钮组
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        self._clean_btn = QPushButton()
        self._close_btn = QPushButton()
        
        self._clean_btn.clicked.connect(self._perform_clean)
        self._close_btn.clicked.connect(self.accept)
        
        btn_layout.addWidget(self._clean_btn)
        btn_layout.addWidget(self._close_btn)
        
        layout.addLayout(btn_layout)
    
    def _retranslate_ui(self):
        tr = lang_manager.tr
        self.setWindowTitle(tr("Clean"))
        self._info_label.setText(tr("Select items to clean"))
        self._clean_group.setTitle(tr("Clean Options"))
        self._logs_check.setText(tr("Clean log files"))
        self._pdf_check.setText(tr("Clean PDF files"))
        self._excel_check.setText(tr("Clean history records"))
        self._clean_btn.setText(tr("Clean"))
        self._close_btn.setText(tr("Close"))
    
    def _perform_clean(self):
        """执行清理操作"""
        tr = lang_manager.tr
        selected_items = []
        
        if self._logs_check.isChecked():
            selected_items.append(("logs", tr("Log files")))
        if self._pdf_check.isChecked():
            selected_items.append(("pdf", tr("PDF files")))
        if self._excel_check.isChecked():
            selected_items.append(("excel", tr("History records")))
        
        if not selected_items:
            QMessageBox.warning(
                self, 
                tr("Warning"), 
                tr("Please select at least one item to clean")
            )
            return
        
        # 确认对话框
        reply = QMessageBox.question(
            self,
            tr("Confirm"),
            tr("Are you sure you want to clean selected items?"),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply != QMessageBox.StandardButton.Yes:
            return
        
        # 执行清理
        total_cleaned = 0
        results = []
        
        for item_type, item_name in selected_items:
            count = self._clean_files(item_type)
            total_cleaned += count
            results.append(f"{item_name}: {count} {tr('files cleaned')}")
        
        # 显示结果
        result_text = "\n".join(results)
        QMessageBox.information(
            self,
            tr("Success"),
            f"{tr('Clean completed')}\n\n{result_text}"
        )
    
    def _clean_files(self, file_type: str) -> int:
        """清理指定类型的文件"""
        base_dir = Path("resources")
        
        if file_type == "logs":
            target_dir = base_dir / "logs"
            pattern = "*.log"
        elif file_type == "pdf":
            target_dir = base_dir / "outputs"
            pattern = "*.pdf"
        elif file_type == "excel":
            target_dir = base_dir / "outputs"
            pattern = "*.xlsx"
        else:
            return 0
        
        if not target_dir.exists():
            return 0
        
        count = 0
        try:
            for file in target_dir.glob(pattern):
                if file.is_file():
                    try:
                        file.unlink()
                        count += 1
                    except Exception as e:
                        pass
        except Exception as e:
            pass
        
        return count


if __name__ == "__main__":
    from PyQt6.QtWidgets import QApplication
    import sys
    
    app = QApplication(sys.argv)
    dialog = CleanDialog()
    dialog.show()
    sys.exit(app.exec())
