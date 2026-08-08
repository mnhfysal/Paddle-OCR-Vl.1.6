import os
import uuid
import tempfile
import logging
import time
from fastapi import APIRouter, UploadFile, File, HTTPException, status
from fastapi.responses import JSONResponse

from app.schemas.resume import StandardResumeSchema
from app.services.ocr_service import ocr_service
from app.services.resume_parser import get_parser

logger = logging.getLogger(__name__)
router = APIRouter()

ALLOWED_TYPES = ["image/jpeg", "image/png", "image/jpg", "image/bmp", "image/webp"]
MAX_FILE_SIZE = 20 * 1024 * 1024  # 20 MB

@router.get("/health")
def health_check():
    return {"status": "ok"}

@router.post("/parse-resume", response_model=StandardResumeSchema)
async def parse_resume(file: UploadFile = File(...)):
    if not file.content_type in ALLOWED_TYPES:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "error": {
                    "code": "INVALID_FILE_TYPE",
                    "message": f"Unsupported file type: {file.content_type}. Only PNG, JPG, JPEG, BMP, WEBP are supported."
                }
            }
        )

    # Read file and check size
    file_bytes = await file.read()
    if len(file_bytes) > MAX_FILE_SIZE:
        return JSONResponse(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            content={
                "error": {
                    "code": "FILE_TOO_LARGE",
                    "message": f"File exceeds maximum size of 20MB."
                }
            }
        )
        
    if len(file_bytes) == 0:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "error": {
                    "code": "EMPTY_FILE",
                    "message": "Uploaded file is empty."
                }
            }
        )

    tmp_path = None
    try:
        # Create temp file
        ext = os.path.splitext(file.filename)[1] if file.filename else ".png"
        tmp_fd, tmp_path = tempfile.mkstemp(prefix="ocr_", suffix=ext)
        with os.fdopen(tmp_fd, 'wb') as f:
            f.write(file_bytes)
            
        logger.info(f"OCR Started: file={file.filename}  size={len(file_bytes)}")
        t0 = time.time()
        
        # 1. OCR Extraction
        ocr_results = ocr_service.process_image(tmp_path)
        
        t_ocr = time.time()
        logger.info(f"OCR Completed: detected {len(ocr_results)} text regions in {t_ocr - t0:.2f}s")
        
        if not ocr_results:
            return JSONResponse(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                content={
                    "error": {
                        "code": "OCR_FAILURE",
                        "message": "Could not extract any text from the image. Ensure the image is a clear scan of a document."
                    }
                }
            )

        # 2. Parsing / Normalization
        logger.info("Parsing Started: converting OCR to structured resume")
        parser = get_parser()
        structured_resume = parser.parse(ocr_results)
        
        t_parse = time.time()
        logger.info(f"Parsing Completed in {t_parse - t_ocr:.2f}s")
        
        return structured_resume
        
    except Exception as e:
        logger.error(f"Failed to process resume: {str(e)}", exc_info=True)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "error": {
                    "code": "PROCESSING_ERROR",
                    "message": f"An error occurred while processing the document: {str(e)}"
                }
            }
        )
    finally:
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except Exception as e:
                logger.warning(f"Failed to delete temp file {tmp_path}: {e}")
