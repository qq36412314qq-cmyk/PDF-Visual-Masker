from pathlib import Path
from typing import Tuple, Optional, List
import fitz
from PIL import Image
import io


class PDFCore:
    def __init__(self, file_path: Path):
        self.file_path = file_path
        self.doc: Optional[fitz.Document] = None

    def load(self) -> Tuple[bool, Optional[str]]:
        try:
            self.doc = fitz.open(str(self.file_path))
            if self.doc.is_encrypted:
                self.doc.close()
                return False, "PDF is encrypted"
            return True, None
        except Exception as e:
            return False, str(e)

    def close(self):
        if self.doc:
            self.doc.close()
            self.doc = None

    @property
    def page_count(self) -> int:
        if not self.doc:
            return 0
        return self.doc.page_count

    def get_page_size(self, page_num: int) -> Tuple[float, float]:
        if not self.doc or page_num < 0 or page_num >= self.page_count:
            return 0, 0
        page = self.doc[page_num]
        rect = page.rect
        return rect.width, rect.height

    def render_page_to_image(self, page_num: int, zoom: float = 2.0) -> Optional[Image.Image]:
        if not self.doc or page_num < 0 or page_num >= self.page_count:
            return None
        page = self.doc[page_num]
        mat = fitz.Matrix(zoom, zoom)
        pix = page.get_pixmap(matrix=mat)
        img_data = pix.tobytes("png")
        return Image.open(io.BytesIO(img_data))

    def save(self, output_path: Path):
        if not self.doc:
            raise RuntimeError("PDF document not loaded")
        self.doc.save(str(output_path), incremental=False, encryption=fitz.PDF_ENCRYPT_NONE)
