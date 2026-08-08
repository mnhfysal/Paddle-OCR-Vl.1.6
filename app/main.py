import logging
import sys
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from app.config import settings
from app.services.ocr_service import ocr_service
from app.api.routes import router

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"API starting — warming up PaddleOCR engine on device='{settings.DEVICE}' ...")
    try:
        ocr_service.initialize(device=settings.DEVICE)
        logger.info("OCR Engine initialized successfully. Ready to accept requests.")
    except Exception as e:
        logger.error(f"CRITICAL: Failed to initialize OCR Engine: {e}", exc_info=True)
        # We don't exit here so the API still comes up and returns 500s instead of silently crashing
    yield
    logger.info("API shutting down.")

app = FastAPI(
    title="PaddleOCR Resume Intelligence API",
    version="1.0.0",
    description="Intelligent OCR pipeline that extracts structured resume data from images.",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)

if __name__ == "__main__":
    # This allows direct execution `python -m app.main`
    # and provides a fallback port if 8000 is taken
    import socket
    
    port = settings.PORT
    
    # Try to find an available port if the configured one is taken
    def is_port_in_use(port: int) -> bool:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            return s.connect_ex(('localhost', port)) == 0

    if is_port_in_use(port):
        logger.warning(f"Port {port} is already in use (WinError 10013 preventative).")
        # Try finding next available port
        for fallback_port in range(port + 1, port + 10):
            if not is_port_in_use(fallback_port):
                logger.info(f"Using fallback port {fallback_port} instead.")
                port = fallback_port
                break
                
    uvicorn.run("app.main:app", host=settings.HOST, port=port, reload=False)
