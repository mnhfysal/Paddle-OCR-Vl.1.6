import requests, json, pathlib, sys

url = "http://localhost:8000/upload/document"
img = pathlib.Path("test_image.png")

with open(img, "rb") as f:
    resp = requests.post(url, files={"file": (img.name, f, "image/png")})

data = resp.json()
print(f"Status  : {resp.status_code}")
print(f"Lines   : {data['line_count']}")
print(f"Time ms : {data['processing_time_ms']}")
print(f"Device  : {data['device']}")
print()
for ln in data["lines"]:
    print(f"  [{ln['confidence']:.3f}]  {ln['text']}")
