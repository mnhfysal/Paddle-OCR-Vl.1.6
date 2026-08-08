import pathlib
import requests

url = "http://localhost:8000/upload/document"
candidates = [
    pathlib.Path("maniha_faisal_resume_highres.png"),
    pathlib.Path("C:/Users/Fate/Downloads/image.png"),
    pathlib.Path("test_image.png")
]

for p in candidates:
    if p.exists():
        print(f"\n==================================================")
        print(f"  POST /upload/document -> {p.name}")
        print(f"==================================================")
        with open(p, "rb") as f:
            resp = requests.post(url, files={"file": (p.name, f, "image/png")})
        
        print(f"HTTP Status : {resp.status_code}")
        if resp.status_code == 200:
            data = resp.json()
            print(f"Lines       : {data['line_count']}")
            print(f"Time (ms)   : {data['processing_time_ms']}")
            print(f"Device      : {data['device']}")
            print(f"\n--- Extracted Text Lines (Sample) ---")
            for idx, line in enumerate(data['lines'][:25], 1):
                print(f"  [{idx:02d}] [{line['confidence']:.3f}] {line['text']}")
        else:
            print(f"Error: {resp.text}")
