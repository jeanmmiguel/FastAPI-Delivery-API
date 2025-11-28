import requests

headers =  {
    "Authorization": "Bearer token"
    
}

requisição = requests.get("http://127.0.0.1:8000/auth/refresh", headers=headers)
print(requisição)
print(requisição.json)