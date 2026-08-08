# Implementation Plan — PaddleOCR VL 1.6 Final Project

## Goal
Expose OCR as an importable module + wire it into a FastAPI upload endpoint + demo video of a scanned résumé producing structured text.

## Architecture

paddleocr-setup/
├── ocr_module/
│   ├── __init__.py          ← re-exports everything cleanly
│   ├── engine.py            ← PaddleOCREngine class (singleton, thread-safe)
│   └── schemas.py           ← Pydantic response models
│
├── api/
│   ├── __init__.py
│   ├── main.py              ← FastAPI app entry point
│   └── routes/
│       ├── __init__.py
│       └── upload.py        ← POST /upload/document → runs OCR, returns JSON
│
├── demo_ocr.py              ← existing CLI (will import from ocr_module)
├── run_ocr_gui.py           ← existing GUI (will import from ocr_module)
├── start_api.bat            ← one-click server launch
└── requirements_api.txt     ← fastapi, uvicorn, python-multipart

## Key design decisions
- ocr_module.engine.PaddleOCREngine is a lazy singleton so the model loads once
- /upload/document accepts multipart image files, saves to temp, runs OCR, deletes temp
- Response JSON: { filename, lines: [{text, confidence, bbox}], processing_time_ms }
- Video: screen-record the Swagger UI (/docs) upload of the résumé → live JSON response
