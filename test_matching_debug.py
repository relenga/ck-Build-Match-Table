#!/usr/bin/env python3
"""
Debug script to check why Step 4 matching rate is low
"""

import requests
import json

def test_matching_debug():
    """Test the Step 4 matching logic with debug info"""
    
    try:
        # First get some buylist data to see CkId format
        print("🔍 Getting buylist data sample...")
        response = requests.get("http://localhost:5000/api/buylist-data")
        if response.status_code == 200:
            buylist_data = response.json()
            if buylist_data and 'data' in buylist_data:
                sample_records = buylist_data['data'][:5]
                print(f"Sample buylist CkId values:")
                for record in sample_records:
                    ck_id = record.get('CkId')
                    print(f"  CkId: {ck_id} (type: {type(ck_id)})")
        
        print("\n" + "="*50)
        
        # Get AllIdentifiers sample to see cardKingdomId format
        print("🔍 Getting AllIdentifiers data sample...")
        response = requests.post("http://localhost:5000/api/load-all-identifiers")
        if response.status_code == 200:
            ai_data = response.json()
            if ai_data and 'sample_data' in ai_data:
                sample_records = ai_data['sample_data']
                print(f"Sample AllIdentifiers cardKingdomId values:")
                for record in sample_records:
                    reg_id = record.get('cardKingdomId')
                    foil_id = record.get('cardKingdomFoilId')
                    print(f"  cardKingdomId: {reg_id}, cardKingdomFoilId: {foil_id}")
                    
                print(f"\nAllIdentifiers stats:")
                stats = ai_data.get('stats', {})
                for key, value in stats.items():
                    print(f"  {key}: {value}")
        
        print("\n" + "="*50)
        print("🧪 Test complete!")
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_matching_debug()