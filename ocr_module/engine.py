"""
ocr_module/engine.py
────────────────────
Thread-safe singleton wrapper around PaddleOCR VL 1.6.

Usage (importable from anywhere):
    from ocr_module.engine import get_engine

    engine = get_engine()               # initialises once, cached thereafter
    result = engine.run("resume.png")   # returns OCRResult
"""

from __future__ import annotations

import os
import time
import threading
import logging
from pathlib import Path
from typing import Optional

from paddleocr import PaddleOCR

from ocr_module.schemas import OCRResult, TextLine, BoundingBox

log = logging.getLogger("ocr_module.engine")


# ─── Singleton state ──────────────────────────────────────────────────────────
_lock: threading.Lock = threading.Lock()
_engine_instance: Optional["PaddleOCREngine"] = None


def get_engine(device: str = "gpu") -> "PaddleOCREngine":
    """Return the singleton PaddleOCREngine, creating it on first call."""
    global _engine_instance
    if _engine_instance is None:
        with _lock:
            if _engine_instance is None:          # double-checked locking
                _engine_instance = PaddleOCREngine(device=device)
    return _engine_instance


# ─── Engine class ─────────────────────────────────────────────────────────────
class PaddleOCREngine:
    """
    Wraps PaddleOCR VL 1.6 in a clean, importable API.

    Attributes
    ----------
    device : str
        Inference device — "gpu" or "cpu".
    ocr : PaddleOCR
        The underlying pipeline object (loaded lazily on first inference).
    """

    MODEL_VERSION = "paddleocr-3.7.0 / paddlepaddle-gpu-3.2.2"

    def __init__(self, device: str = "gpu") -> None:
        self.device = device
        self._ocr: Optional[PaddleOCR] = None
        self._init_lock = threading.Lock()
        log.info("PaddleOCREngine created (device=%s, lazy load)", device)

    # ── Private ────────────────────────────────────────────────────────────────
    def _load(self) -> None:
        """Lazy-load the model on first inference call."""
        if self._ocr is not None:
            return
        with self._init_lock:
            if self._ocr is not None:
                return
            log.info("Loading PaddleOCR VL model on device='%s' …", self.device)
            self._ocr = PaddleOCR(
                use_textline_orientation=True,
                lang="en",
                device=self.device,
            )
            log.info("PaddleOCR VL model ready.")

    @staticmethod
    def _parse_bbox(poly) -> Optional[BoundingBox]:
        """Convert a 4-point polygon array to BoundingBox."""
        try:
            pts = poly.tolist()
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
            return BoundingBox(
                x_min=int(min(xs)), y_min=int(min(ys)),
                x_max=int(max(xs)), y_max=int(max(ys)),
            )
        except Exception:
            return None

    # ── Public API ────────────────────────────────────────────────────────────
    def run(self, image_path: str | Path, filename: str | None = None) -> OCRResult:
        """
        Run OCR on *image_path* and return a structured :class:`OCRResult`.

        Parameters
        ----------
        image_path : str | Path
            Absolute or relative path to the image file.
        filename : str, optional
            Original filename to embed in the result (defaults to basename).
        """
        image_path = Path(image_path)
        if not image_path.exists():
            raise FileNotFoundError(f"Image not found: {image_path}")

        self._load()

        fname = filename or image_path.name
        t0 = time.perf_counter()

        raw = list(self._ocr.predict(str(image_path)))

        elapsed_ms = (time.perf_counter() - t0) * 1000.0

        lines: list[TextLine] = []
        for page in raw:
            texts  = page.get("rec_texts",  [])
            scores = page.get("rec_scores", [])
            polys  = page.get("rec_polys",  [None] * len(texts))

            for text, score, poly in zip(texts, scores, polys):
                bbox = self._parse_bbox(poly) if poly is not None else None
                lines.append(TextLine(
                    text=text,
                    confidence=round(float(score), 4),
                    bbox=bbox,
                ))

        log.info(
            "OCR finished: file=%s  lines=%d  time=%.1f ms  device=%s",
            fname, len(lines), elapsed_ms, self.device,
        )

        return OCRResult(
            filename=fname,
            page_count=len(raw),
            line_count=len(lines),
            lines=lines,
            processing_time_ms=round(elapsed_ms, 2),
            device=self.device,
            model_version=self.MODEL_VERSION,
        )
