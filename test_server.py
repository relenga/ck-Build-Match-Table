import requests
import json

# Test server connection
try:
    r = requests.get('http://localhost:5000/api/buylist-data')
    print(f'Status: {r.status_code}')
    if r.status_code == 200:
        data = r.json()
        print(f'Records: {len(data["data"])}')
        print(f'Sample record: {data["data"][0]}')
    else:
        print(f'Error: {r.text}')
except Exception as e:
    print(f'Connection error: {e}')