import requests

API_URL = "https://api-inference.huggingface.co/models/microsoft/table-transformer-structure-recognition"
headers = {"Authorization": "Bearer REMOVED_SECRET"}

def query(filename):
    with open(filename, "rb") as f:
        data = f.read()
    response = requests.post(API_URL, headers=headers, data=data)
    return response.json()

output = query("./0.png")
for item in output:
    print(item)