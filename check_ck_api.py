import requests

print("Testing Card Kingdom API...")
try:
    url = "https://api.cardkingdom.com/api/pricelist"
    response = requests.get(url, timeout=30)
    
    print(f"Status: {response.status_code}")
    print(f"Content type: {response.headers.get('content-type')}")
    print(f"First 500 characters:")
    print(response.text[:500])
    print("=" * 50)
    print(f"Last 200 characters:")
    print(response.text[-200:])
    
except Exception as e:
    print(f"Error: {e}")