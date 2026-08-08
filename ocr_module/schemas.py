"""
ocr_module/schemas.py
─────────────────────
Pydantic models for the OCR API response.
"""

from __future__ import annotations
from typing import List, Optional
from pydantic import BaseModel, Field


class BoundingBox(BaseModel):
    """Four corner points of a detected text line polygon."""
    x_min: int = Field(..., description="Left boundary (pixels)")
    y_min: int = Field(..., description="Top boundary (pixels)")
    x_max: int = Field(..., description="Right boundary (pixels)")
    y_max: int = Field(..., description="Bottom boundary (pixels)")


class TextLine(BaseModel):
    """A single detected line of text with its confidence score."""
    text: str = Field(..., description="Recognised text string")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Model confidence [0–1]")
    bbox: Optional[BoundingBox] = Field(None, description="Bounding box in the image")


class OCRResult(BaseModel):
    """Full OCR result for one document image."""
    filename: str = Field(..., description="Original uploaded filename")
    page_count: int = Field(1, description="Number of pages processed")
    line_count: int = Field(..., description="Total text lines detected")
    lines: List[TextLine] = Field(..., description="All detected text lines")
    processing_time_ms: float = Field(..., description="Inference wall-clock time (ms)")
    device: str = Field(..., description="Inference device used (gpu / cpu)")
    model_version: str = Field("paddleocr-3.7.0 / paddlepaddle-gpu-3.2.2",
                                description="Model stack version string")

    class Config:
        json_schema_extra = {
            "example": {
                "filename": "resume.png",
                "page_count": 1,
                "line_count": 42,
                "lines": [
                    {"text": "MANIHA FAISAL", "confidence": 0.999, "bbox": {"x_min": 200, "y_min": 40, "x_max": 500, "y_max": 70}},
                    {"text": "BIOINFORMATICIAN", "confidence": 0.998, "bbox": {"x_min": 200, "y_min": 75, "x_max": 420, "y_max": 98}},
                ],
                "processing_time_ms": 1240.5,
                "device": "gpu",
                "model_version": "paddleocr-3.7.0 / paddlepaddle-gpu-3.2.2"
            }
        }
