from pathlib import Path
from typing import List, Dict, Optional, Tuple
import fitz
import io
from PIL import Image
from app.config.constants import TEMP_DIR


try:
    from paddleocr import PaddleOCR
    PADDLEOCR_AVAILABLE = True
except ImportError:
    PADDLEOCR_AVAILABLE = False


class OCRCore:
    def __init__(self, lang: str = "ch"):
        self.lang = lang
        self.ocr = None
        if PADDLEOCR_AVAILABLE:
            try:
                self.ocr = PaddleOCR(use_angle_cls=True, lang=lang, show_log=False)
            except:
                self.ocr = None

    @property
    def available(self) -> bool:
        return self.ocr is not None

    def page_to_image(self, page: fitz.Page, zoom: float = 2.0) -> Image.Image:
        mat = fitz.Matrix(zoom, zoom)
        pix = page.get_pixmap(matrix=mat)
        img_data = pix.tobytes("png")
        return Image.open(io.BytesIO(img_data))

    def recognize_page(self, page: fitz.Page, zoom: float = 2.0) -> List[Dict]:
        if not self.available:
            return []
        
        result = []
        try:
            img = self.page_to_image(page, zoom)
            img_path = TEMP_DIR / f"ocr_temp_{id(page)}.png"
            img.save(str(img_path))
            
            ocr_result = self.ocr.ocr(str(img_path), cls=True)
            if ocr_result and ocr_result[0]:
                for line in ocr_result[0]:
                    if line:
                        bbox = line[0]
                        text_info = line[1]
                        text = text_info[0]
                        confidence = text_info[1]
                        
                        x_coords = [p[0] for p in bbox]
                        y_coords = [p[1] for p in bbox]
                        x1 = min(x_coords) / zoom
                        y1 = min(y_coords) / zoom
                        x2 = max(x_coords) / zoom
                        y2 = max(y_coords) / zoom
                        
                        result.append({
                            "text": text,
                            "confidence": confidence,
                            "rect": [x1, y1, x2, y2]
                        })
            
            if img_path.exists():
                img_path.unlink()
                
        except Exception as e:
            pass
        
        return result
