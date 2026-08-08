import requests
import json

url = "http://localhost:8000/parse-resume"
with open('maniha_faisal_resume_highres.png', 'rb') as f:
    files = {'file': ('maniha_faisal_resume_highres.png', f, 'image/png')}
    response = requests.post(url, files=files)

print("Status:", response.status_code)
if response.status_code == 200:
    print(json.dumps(response.json(), indent=2))
else:
    print(response.text)
