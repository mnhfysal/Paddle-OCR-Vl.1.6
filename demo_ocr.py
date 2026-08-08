"""
demo_ocr.py
───────────
Command-line interface that uses the ocr_module importable package.

Usage:
    python demo_ocr.py <path/to/image.png>
"""

import sys
import json
from pathlib import Path

# ── Use our importable module (not raw PaddleOCR directly) ───────────────────
from ocr_module import get_engine


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python demo_ocr.py <path/to/image>")
        print("\nExample:")
        print("  python demo_ocr.py resume.png")
        sys.exit(0)

    image_path = Path(sys.argv[1])
    if not image_path.exists():
        print(f"[ERROR] File not found: {image_path}")
        sys.exit(1)

    print(f"\n{'='*60}")
    print("  PaddleOCR VL 1.6  —  CLI Document Analyser")
    print(f"{'='*60}")
    print(f"  Image : {image_path.resolve()}")
    print(f"{'='*60}\n")

    engine = get_engine(device="gpu")
    result = engine.run(image_path)

    print(f"{'─'*60}")
    print(f"  Lines detected   : {result.line_count}")
    print(f"  Processing time  : {result.processing_time_ms:.1f} ms")
    print(f"  Device           : {result.device.upper()}")
    print(f"{'─'*60}\n")

    for i, line in enumerate(result.lines, 1):
        bar = "█" * int(line.confidence * 20)
        print(f"  [{i:>3}] [{line.confidence:.3f}] {bar:<20}  {line.text}")

    print(f"\n{'─'*60}")
    print("  JSON output:")
    print(f"{'─'*60}")
    print(result.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
