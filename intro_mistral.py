import requests

response = requests.post(
    url="http://localhost:11434/api/generate",
    json={"model":"mistral", "prompt":"qu'est-ce que AI?","stream":False},
    )

print(response.json()["response"])