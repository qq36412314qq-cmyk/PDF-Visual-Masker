from pathlib import Path
from typing import List, Optional
from app.config.constants import PDF_SUFFIXES


def get_output_path(input_path: Path, output_dir: Optional[Path] = None) -> Path:
    if output_dir is None:
        output_dir = input_path.parent
    stem = input_path.stem
    suffix = input_path.suffix
    output_path = output_dir / f"{stem}_masked{suffix}"
    counter = 1
    while output_path.exists():
        output_path = output_dir / f"{stem}_masked_{counter}{suffix}"
        counter += 1
    return output_path


def find_pdf_files(directory: Path, recursive: bool = True) -> List[Path]:
    pdf_files = []
    pattern = "**/*.pdf" if recursive else "*.pdf"
    for pdf_path in directory.glob(pattern):
        if pdf_path.is_file():
            pdf_files.append(pdf_path)
    return pdf_files


def validate_pdf_path(file_path: Path) -> bool:
    if not file_path.exists():
        return False
    if not file_path.is_file():
        return False
    if file_path.suffix.lower() not in PDF_SUFFIXES:
        return False
    return True
