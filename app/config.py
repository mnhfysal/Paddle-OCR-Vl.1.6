import os

class Config:
    PORT = int(os.environ.get("PORT", 8000))
    HOST = os.environ.get("HOST", "0.0.0.0")
    DEVICE = os.environ.get("OCR_DEVICE", "gpu")
    
settings = Config()
