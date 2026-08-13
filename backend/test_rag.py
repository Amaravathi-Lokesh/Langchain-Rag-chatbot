import requests

token = "eyJhbGciOiJFUzI1NiIsImtpZCI6ImYwYzc4Y2MyLTUyOWEtNDJlOC1hYjdlLWQ5NzRiMjhiYzcxOSIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJodHRwczovL2RpZ3hianJkamZqZWpoaGR4ZWVuLnN1cGFiYXNlLmNvL2F1dGgvdjEiLCJzdWIiOiIzYTVhYWFiZi00MTE3LTQ5MWYtODM4MS02ZmM1NTgzODAxMTMiLCJhdWQiOiJhdXRoZW50aWNhdGVkIiwiZXhwIjoxNzg2NTQ3MjczLCJpYXQiOjE3ODY1NDM2NzMsImVtYWlsIjoiYW1hcmFAZ21haWwuY29tIiwicGhvbmUiOiIiLCJhcHBfbWV0YWRhdGEiOnsicHJvdmlkZXIiOiJlbWFpbCIsInByb3ZpZGVycyI6WyJlbWFpbCJdfSwidXNlcl9tZXRhZGF0YSI6eyJlbWFpbF92ZXJpZmllZCI6dHJ1ZX0sInJvbGUiOiJhdXRoZW50aWNhdGVkIiwiYWFsIjoiYWFsMSIsImFtciI6W3sibWV0aG9kIjoicGFzc3dvcmQiLCJ0aW1lc3RhbXAiOjE3ODY1NDM2NzN9XSwic2Vzc2lvbl9pZCI6IjI1NmNlNDIzLWE4NTctNDM3Zi1hM2ZmLTE3NWEyMjliZDQ5MSIsImlzX2Fub255bW91cyI6ZmFsc2V9.I2cYT9WlfZ7XCMYb0yoBLR_8JWTYSZK3VzfcrFebw7dYHbQZynrbAwBAqbHsTP4VhWZYv38qF0ZamEEJ938-3A"

response = requests.post(
    "http://127.0.0.1:8000/chat",
    headers={
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    },
    json={
        "query": "What is Big Data?",
        "top_k": 5,
    },
)

print(response.status_code)
print(response.text)