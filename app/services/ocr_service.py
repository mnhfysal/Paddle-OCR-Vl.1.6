import logging
from pathlib import Path
from typing import Dict, Any, List

# Re-use our existing thread-safe OCR engine wrapper
from ocr_module.engine import get_engine

logger = logging.getLogger(__name__)

class OCRService:
    def __init__(self):
        self.engine = None

    def initialize(self, device: str = "gpu"):
        """Initialize OCR engine ONCE at application startup"""
        logger.info(f"Initializing PaddleOCR Engine on {device}...")
        self.engine = get_engine(device=device)
        # Force a lazy load immediately during startup so API doesn't hang on first request
        self.engine._load()
        logger.info("PaddleOCR Engine initialization complete.")

    def process_image(self, image_path: str) -> List[Dict[str, Any]]:
        """
        Run OCR on the image and return a list of dictionaries containing text and bbox.
        """
        if not self.engine:
            raise RuntimeError("OCR Engine not initialized. Call initialize() first.")
            
        result = self.engine.run(image_path)
        
        # Convert our raw Result objects into a clean dictionary list for the parser
        parsed_lines = []
        for line in result.lines:
            parsed_lines.append({
                "text": line.text,
                "confidence": line.confidence,
                "bbox": {
                    "x_min": line.bbox.x_min,
                    "y_min": line.bbox.y_min,
                    "x_max": line.bbox.x_max,
                    "y_max": line.bbox.y_max
                }
            })
            
        return parsed_lines

# Singleton instance
ocr_service = OCRService()
