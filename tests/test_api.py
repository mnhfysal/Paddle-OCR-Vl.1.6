import pytest
from fastapi.testclient import TestClient
import pathlib
import io
import json

from app.main import app

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_parse_resume_invalid_type():
    # Test uploading a text file (not an image)
    file_content = b"This is a text file."
    response = client.post(
        "/parse-resume",
        files={"file": ("test.txt", io.BytesIO(file_content), "text/plain")}
    )
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "INVALID_FILE_TYPE"

def test_parse_resume_empty_file():
    # Test uploading an empty image
    response = client.post(
        "/parse-resume",
        files={"file": ("empty.png", io.BytesIO(b""), "image/png")}
    )
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "EMPTY_FILE"
