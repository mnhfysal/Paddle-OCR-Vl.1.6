"""
ocr_module/__init__.py
──────────────────────
Public surface of the ocr_module package.

    from ocr_module import get_engine, OCRResult, TextLine
"""

from ocr_module.engine import get_engine, PaddleOCREngine
from ocr_module.schemas import OCRResult, TextLine, BoundingBox

__all__ = [
    "get_engine",
    "PaddleOCREngine",
    "OCRResult",
    "TextLine",
    "BoundingBox",
]
