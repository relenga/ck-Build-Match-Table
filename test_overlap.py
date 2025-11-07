#!/usr/bin/env python3
"""
Test if there's overlap between buylist CkIds and AllIdentifiers cardKingdomIds
"""

import requests
import json

def test_overlap():
    """Test overlap between buylist and AllIdentifiers"""
    
    try:
        # Get buylist data
        print("📋 Getting buylist data...")
        response = requests.get("http://localhost:5000/api/buylist-data")
        buylist_data = response.json()
        
        if buylist_data and 'data' in buylist_data:
            # Get first 100 CkIds as test sample
            buylist_ck_ids = set()
            for record in buylist_data['data'][:100]:
                ck_id = record.get('CkId')
                if ck_id:
                    buylist_ck_ids.add(str(ck_id))  # Convert to string
            
            print(f"Sample buylist CkIds (first 100): {sorted(list(buylist_ck_ids))[:10]}...")
        
        # Get AllIdentifiers data
        print("\n🔍 Getting AllIdentifiers data...")
        response = requests.post("http://localhost:5000/api/load-all-identifiers")
        ai_data = response.json()
        
        if ai_data and 'sample_data' in ai_data:
            # Collect all cardKingdomIds from sample
            ai_ck_ids = set()
            for record in ai_data['sample_data']:
                reg_id = record.get('cardKingdomId', '').strip()
                foil_id = record.get('cardKingdomFoilId', '').strip()
                
                if reg_id:
                    ai_ck_ids.add(reg_id)
                if foil_id:
                    ai_ck_ids.add(foil_id)
            
            print(f"Sample AllIdentifiers CkIds: {sorted(list(ai_ck_ids))}")
        
        # Check for overlap
        print(f"\n🔍 Checking overlap...")
        overlap = buylist_ck_ids.intersection(ai_ck_ids)
        print(f"Overlapping IDs in samples: {overlap}")
        
        if not overlap:
            print("❌ No overlap found in samples - this suggests:")
            print("   1. Data type conversion issues")
            print("   2. Different ID ranges/sets")
            print("   3. Missing data processing")
        else:
            print(f"✅ Found {len(overlap)} overlapping IDs in samples!")
        
        # Show some specific examples for manual verification
        print(f"\n📊 Manual check examples:")
        print(f"Buylist CkId 28185 in AllIdentifiers? Check if 28185 exists...")
        print(f"Buylist CkId 110705 in AllIdentifiers? Check if 110705 exists...")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_overlap()