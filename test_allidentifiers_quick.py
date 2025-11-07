#!/usr/bin/env python3
"""
Quick test of AllIdentifiers loading with artificial data for testing
"""

import requests
import json

def test_quick_allidentifiers():
    """Test AllIdentifiers endpoint with mock data"""
    
    print("Testing AllIdentifiers endpoint with mock data...")
    
    # Create minimal test data that mimics AllIdentifiers structure
    test_data = {
        "meta": {
            "date": "2025-11-06",
            "version": "5.2.2"
        },
        "data": {
            "test-uuid-1": {
                "name": "Lightning Bolt",
                "setCode": "LEA",
                "number": "161",
                "identifiers": {
                    "cardKingdomId": "12345",
                    "scryfallId": "test-scryfall-1"
                }
            },
            "test-uuid-2": {
                "name": "Black Lotus", 
                "setCode": "LEA",
                "number": "232",
                "identifiers": {
                    "cardKingdomId": "54321",
                    "cardKingdomFoilId": "54322",
                    "scryfallId": "test-scryfall-2"
                }
            },
            "test-uuid-3": {
                "name": "Island",
                "setCode": "LEA", 
                "number": "290",
                "identifiers": {
                    "scryfallId": "test-scryfall-3"
                    # No Card Kingdom IDs - should be filtered out
                }
            }
        }
    }
    
    try:
        # Test the processing logic by sending the test data to backend
        response = requests.post(
            "http://localhost:5000/api/test-allidentifiers-processing",
            json=test_data,
            headers={'Content-Type': 'application/json'},
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Test successful!")
            print(f"Response: {json.dumps(result, indent=2)}")
            return True
        else:
            print(f"❌ Error: HTTP {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Connection refused - is the backend server running?")
        return False
    except requests.exceptions.Timeout:
        print("❌ Request timed out")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    success = test_quick_allidentifiers()
    exit(0 if success else 1)