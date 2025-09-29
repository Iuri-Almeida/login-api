import requests


headers = {
    "Authorization": "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ1c2VyQGV4YW1wbGUuY29tIiwiZXhwIjoxNzU5MDI1OTY5fQ.LfsLXcdcHYVTDJgXi5Pb3oqRJqd7Mz83E_CWhItLUbA"
}

resp = requests.post(url="http://127.0.0.1:8000/auth/refresh-token", headers=headers)

print(resp)
print(resp.json())
