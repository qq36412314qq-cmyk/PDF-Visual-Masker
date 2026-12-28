from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PyQt6.QtCore import Qt, QRectF, QPointF, pyqtSignal
from PyQt6.QtGui import QPainter, QPen, QColor, QPixmap, QImage
from typing import List, Dict, Optional
from PIL import Image
import fitz


class CoordinatePicker(QWidget):
    text_extracted = pyqtSignal(str)
    title_mode_ended = pyqtSignal()
    selections_changed = pyqtSignal()  # 当选择改变时发出（添加或清除）
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(400, 500)
        self._pixmap: Optional[QPixmap] = None
        self._scale = 1.0
        self._offset = QPointF(0, 0)
        self._is_selecting = False
        self._selection_start: Optional[QPointF] = None
        self._current_end: Optional[QPointF] = None
        self._selections_pixmap: List[Dict] = []
        self._page_width = 0.0
        self._page_height = 0.0
        self._coordinate_label = QLabel("Coordinates: (0, 0) - (0, 0)")
        
        self._mosaic_width_limit = 0
        self._mosaic_height_limit = 0
        
        self._pdf_page = None
        
        self._is_title_mode = False
        self._setup_ui()
        self.setMouseTracking(True)

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.addWidget(self._coordinate_label)
        layout.addStretch()

    def set_page_image(self, pil_image: Image.Image, page_width: float, page_height: float, pdf_page=None):
        self._page_width = page_width
        self._page_height = page_height
        self._pdf_page = pdf_page
        
        if pil_image.mode == "RGBA":
            pil_image = pil_image.convert("RGB")
        elif pil_image.mode != "RGB":
            pil_image = pil_image.convert("RGB")
        
        bytes_per_line = pil_image.width * 3
        qimage = QImage(pil_image.tobytes("raw", "RGB"), pil_image.width, pil_image.height,
                        bytes_per_line, QImage.Format.Format_RGB888)
        self._pixmap = QPixmap.fromImage(qimage)
        
        self._fit_to_window()
        self.update()

    def set_mosaic_limits(self, width_limit: int, height_limit: int):
        self._mosaic_width_limit = width_limit
        self._mosaic_height_limit = height_limit
    
    def set_title_mode(self, enabled: bool):
        self._is_title_mode = enabled
        self.update()

    def _fit_to_window(self):
        if self._pixmap and not self._pixmap.isNull():
            pix_size = self._pixmap.size()
            widget_size = self.size()
            
            if pix_size.width() > 0 and pix_size.height() > 0:
                scale_x = (widget_size.width() - 20) / pix_size.width()
                scale_y = (widget_size.height() - 50) / pix_size.height()
                self._scale = min(scale_x, scale_y, 1.0)
                self._offset = QPointF(
                    (widget_size.width() - pix_size.width() * self._scale) / 2,
                    (widget_size.height() - pix_size.height() * self._scale) / 2
                )
            else:
                self._scale = 1.0
                self._offset = QPointF(10, 10)

    def clear_selections(self):
        self._selections_pixmap.clear()
        self._current_end = None
        self.update()
        self.selections_changed.emit()  # 发出选择改变信号

    def get_selections(self) -> List[Dict]:
        import logging
        logger = logging.getLogger("pdf_masker")
        logger.info(f"[CoordinatePicker] get_selections called, _selections_pixmap: {self._selections_pixmap}")
        result = []
        for sel in self._selections_pixmap:
            page1 = self._pixmap_to_page(QPointF(sel["x1"], sel["y1"]))
            page2 = self._pixmap_to_page(QPointF(sel["x2"], sel["y2"]))
            converted = {
                "x1": min(page1.x(), page2.x()),
                "y1": min(page1.y(), page2.y()),
                "x2": max(page1.x(), page2.x()),
                "y2": max(page1.y(), page2.y())
            }
            result.append(converted)
        logger.info(f"[CoordinatePicker] get_selections returning: {result}")
        return result
    
    def set_selections(self, page_selections: List[Dict]):
        """设置选择（用PDF页面坐标），用于显示已保存的区域"""
        import logging
        logger = logging.getLogger("pdf_masker")
        self._selections_pixmap.clear()
        
        for sel in page_selections:
            # 将页面坐标转换为 pixmap 坐标
            pix1 = self._page_to_pixmap(QPointF(sel["x1"], sel["y1"]))
            pix2 = self._page_to_pixmap(QPointF(sel["x2"], sel["y2"]))
            self._selections_pixmap.append({
                "x1": pix1.x(),
                "y1": pix1.y(),
                "x2": pix2.x(),
                "y2": pix2.y()
            })
        
        logger.info(f"[CoordinatePicker] set_selections called, page_selections: {page_selections}, set pixmap selections: {self._selections_pixmap}")
        self.update()
        self.selections_changed.emit()  # 发出选择改变信号（虽然是我们设置的）
    
    def _page_to_pixmap(self, page_pos: QPointF) -> QPointF:
        """将PDF页面坐标转换为pixmap坐标"""
        if self._pixmap is None or self._pixmap.isNull():
            return QPointF(0, 0)
        
        x = (page_pos.x() / self._page_width) * self._pixmap.width()
        y = (page_pos.y() / self._page_height) * self._pixmap.height()
        return QPointF(x, y)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.fillRect(self.rect(), QColor(200, 200, 200))
        
        if self._pixmap and not self._pixmap.isNull():
            painter.save()
            painter.translate(self._offset)
            painter.scale(self._scale, self._scale)
            painter.drawPixmap(0, 0, self._pixmap)
            
            pen = QPen(QColor(255, 0, 0), 2.0 / self._scale)
            brush = QColor(255, 0, 0, 100)
            
            for sel in self._selections_pixmap:
                rect = QRectF(sel["x1"], sel["y1"], 
                            sel["x2"] - sel["x1"], sel["y2"] - sel["y1"])
                painter.setPen(pen)
                painter.setBrush(brush)
                painter.drawRect(rect)
            
            if self._current_end is not None and self._is_selecting and self._selection_start is not None:
                x1 = min(self._selection_start.x(), self._current_end.x())
                y1 = min(self._selection_start.y(), self._current_end.y())
                x2 = max(self._selection_start.x(), self._current_end.x())
                y2 = max(self._selection_start.y(), self._current_end.y())
                
                dash_pen = QPen(QColor(255, 0, 0), 2.0 / self._scale)
                dash_pen.setStyle(Qt.PenStyle.DashLine)
                painter.setPen(dash_pen)
                painter.setBrush(brush)
                painter.drawRect(QRectF(x1, y1, x2 - x1, y2 - y1))
            
            painter.restore()
    
    def mouseMoveEvent(self, event):
        widget_pos = QPointF(event.position())
        
        if self._is_selecting and self._selection_start is not None:
            if self._pixmap and not self._pixmap.isNull():
                if self._is_point_in_image(widget_pos):
                    pix_pos = self._widget_to_pixmap(widget_pos)
                    self._current_end = pix_pos
                    
                    x1 = min(self._selection_start.x(), self._current_end.x())
                    y1 = min(self._selection_start.y(), self._current_end.y())
                    x2 = max(self._selection_start.x(), self._current_end.x())
                    y2 = max(self._selection_start.y(), self._current_end.y())
                    
                    width = x2 - x1
                    height = y2 - y1
                    
                    if self._mosaic_width_limit > 0 and width > self._mosaic_width_limit * self._scale:
                        x2 = x1 + self._mosaic_width_limit * self._scale
                        self._current_end = QPointF(x2, self._current_end.y())
                    
                    if self._mosaic_height_limit > 0 and height > self._mosaic_height_limit * self._scale:
                        y2 = y1 + self._mosaic_height_limit * self._scale
                        self._current_end = QPointF(self._current_end.x(), y2)
                    
                    x2 = max(x1 + 1, x2)
                    y2 = max(y1 + 1, y2)
                    
                    page1 = self._pixmap_to_page(QPointF(x1, y1))
                    page2 = self._pixmap_to_page(QPointF(x2, y2))
                    self._coordinate_label.setText(
                        f"Coordinates: ({page1.x():.1f}, {page1.y():.1f}) - "
                        f"({page2.x():.1f}, {page2.y():.1f})"
                    )
                    
                    self.update()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.RightButton:
            if self._is_title_mode:
                self._is_title_mode = False
                self.title_mode_ended.emit()
            return
        
        if event.button() == Qt.MouseButton.LeftButton:
            widget_pos = QPointF(event.pos())
            if self._is_point_in_image(widget_pos):
                self._is_selecting = True
                self._selection_start = self._widget_to_pixmap(widget_pos)
                self._current_end = self._selection_start
    
    def mouseReleaseEvent(self, event):
        import logging
        logger = logging.getLogger("pdf_masker")
        
        if event.button() == Qt.MouseButton.LeftButton and self._is_selecting:
            logger.info(f"[CoordinatePicker] Mouse released, is_selecting=True")
            self._is_selecting = False
            
            if self._current_end is not None and self._selection_start is not None:
                x1 = min(self._selection_start.x(), self._current_end.x())
                y1 = min(self._selection_start.y(), self._current_end.y())
                x2 = max(self._selection_start.x(), self._current_end.x())
                y2 = max(self._selection_start.y(), self._current_end.y())
                
                logger.info(f"[CoordinatePicker] Raw pixmap coords: ({x1}, {y1}) - ({x2}, {y2})")
                
                width = x2 - x1
                height = y2 - y1
                
                if self._mosaic_width_limit > 0 and width > self._mosaic_width_limit * self._scale:
                    x2 = x1 + self._mosaic_width_limit * self._scale
                
                if self._mosaic_height_limit > 0 and height > self._mosaic_height_limit * self._scale:
                    y2 = y1 + self._mosaic_height_limit * self._scale
                
                x2 = max(x1 + 1, x2)
                y2 = max(y1 + 1, y2)
                
                if not self._is_title_mode:
                    selection = {
                        "x1": x1,
                        "y1": y1,
                        "x2": x2,
                        "y2": y2
                    }
                    self._selections_pixmap.append(selection)
                    logger.info(f"[CoordinatePicker] Added to selections: {selection}, total selections: {len(self._selections_pixmap)}")
                    self.selections_changed.emit()  # 发出选择改变信号
                
                if self._pdf_page is not None and self._is_title_mode:
                    # 只有在标题模式下才提取文本
                    try:
                        page1 = self._pixmap_to_page(QPointF(x1, y1))
                        page2 = self._pixmap_to_page(QPointF(x2, y2))
                        x1_page, y1_page = page1.x(), page1.y()
                        x2_page, y2_page = page2.x(), page2.y()
                        
                        x0 = min(x1_page, x2_page)
                        y0 = min(y1_page, y2_page)
                        x1_val = max(x1_page, x2_page)
                        y1_val = max(y1_page, y2_page)
                        
                        clip_rect = fitz.Rect(x0, y0, x1_val, y1_val)
                        text = self._pdf_page.get_text("text", clip=clip_rect)
                        text = text.strip()
                        
                        if text:
                            self.text_extracted.emit(text)
                    except Exception as e:
                        # 如果 PDF 页面无效，不进行文字提取，继续执行
                        pass
                
                if self._is_title_mode:
                    self._is_title_mode = False
                    self.title_mode_ended.emit()
            
            self._current_end = None
            self._selection_start = None
            self.update()

    def _is_point_in_image(self, widget_pos: QPointF) -> bool:
        if self._pixmap is None or self._pixmap.isNull():
            return False
        
        x = (widget_pos.x() - self._offset.x()) / self._scale
        y = (widget_pos.y() - self._offset.y()) / self._scale
        
        return 0 <= x <= self._pixmap.width() and 0 <= y <= self._pixmap.height()

    def _widget_to_pixmap(self, widget_pos: QPointF) -> QPointF:
        x = (widget_pos.x() - self._offset.x()) / self._scale
        y = (widget_pos.y() - self._offset.y()) / self._scale
        return QPointF(x, y)

    def _pixmap_to_page(self, pix_pos: QPointF) -> QPointF:
        if self._pixmap is None or self._pixmap.isNull():
            return QPointF(0, 0)
        
        x = (pix_pos.x() / self._pixmap.width()) * self._page_width
        y = (pix_pos.y() / self._pixmap.height()) * self._page_height
        return QPointF(x, y)

    def resizeEvent(self, event):
        self._fit_to_window()
        self.update()
