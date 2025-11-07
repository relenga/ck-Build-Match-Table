#!/usr/bin/env python3
"""
Test the backend AllIdentifiers endpoint directly
"""

import requests
import json

def test_backend_endpoint():
    try:
        print("Testing backend AllIdentifiers endpoint...")
        
        # Test the endpoint
        response = requests.post("http://localhost:5000/api/load-all-identifiers", timeout=120)
        
        print(f"Status Code: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            data = response.json()
            print("\n✅ Success! Response data:")
            print(f"Message: {data.get('message', 'N/A')}")
            
            stats = data.get('stats', {})
            print(f"\nStatistics:")
            for key, value in stats.items():
                print(f"  {key}: {value}")
            
            sample_data = data.get('sample_data', [])
            print(f"\nSample data count: {len(sample_data)}")
            if sample_data:
                print("First sample record keys:", list(sample_data[0].keys()))
                
        else:
            print(f"\n❌ Error! Status: {response.status_code}")
            try:
                error_data = response.json()
                print(f"Error details: {error_data}")
            except:
                print(f"Error text: {response.text}")
                
    except requests.exceptions.ConnectionError:
        print("❌ Connection refused - is the backend server running?")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_backend_endpoint()