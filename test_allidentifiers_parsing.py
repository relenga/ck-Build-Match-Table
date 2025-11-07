#!/usr/bin/env python3
"""
Quick diagnostic test for AllIdentifiers parsing
"""

import requests
import json
import pandas as pd

def test_allidentifiers_parsing():
    try:
        print("Testing AllIdentifiers.json parsing...")
        
        # Download the file
        print("1. Downloading AllIdentifiers.json...")
        response = requests.get("https://mtgjson.com/api/v5/AllIdentifiers.json", timeout=60)
        response.raise_for_status()
        
        print(f"   Response size: {len(response.content):,} bytes")
        
        # Parse JSON
        print("2. Parsing JSON...")
        identifiers_json = response.json()
        
        print(f"   JSON keys: {list(identifiers_json.keys())}")
        
        if 'data' in identifiers_json:
            data_section = identifiers_json['data']
            print(f"   Data section type: {type(data_section)}")
            print(f"   Data section size: {len(data_section):,} items")
            
            # Get first few items to examine structure
            first_few = list(data_section.items())[:3]
            
            for i, (uuid, card_data) in enumerate(first_few):
                print(f"\n   Item {i+1}:")
                print(f"     UUID: {uuid}")
                print(f"     Card data keys: {list(card_data.keys())}")
                
                if 'identifiers' in card_data:
                    identifiers = card_data['identifiers']
                    print(f"     Identifiers: {list(identifiers.keys())}")
                    
                    if 'cardKingdomId' in identifiers:
                        print(f"     cardKingdomId: {identifiers['cardKingdomId']}")
                    if 'cardKingdomFoilId' in identifiers:
                        print(f"     cardKingdomFoilId: {identifiers['cardKingdomFoilId']}")
        
        # Test flattening logic
        print("\n3. Testing flattening logic...")
        records = []
        count = 0
        
        for uuid, card_data in identifiers_json['data'].items():
            # Create a flattened record with the UUID and all card data
            record = {'uuid': uuid}
            record.update(card_data)  # Add all card fields
            
            # Also flatten the identifiers if they exist
            if 'identifiers' in card_data:
                for id_key, id_value in card_data['identifiers'].items():
                    record[id_key] = id_value
            
            records.append(record)
            count += 1
            
            if count >= 1000:  # Just test first 1000 records
                break
        
        print(f"   Created {len(records):,} flattened records")
        
        # Convert to DataFrame
        df = pd.DataFrame(records)
        print(f"   DataFrame shape: {df.shape}")
        print(f"   DataFrame columns: {list(df.columns)}")
        
        # Check for cardKingdomId
        if 'cardKingdomId' in df.columns:
            ck_id_count = df['cardKingdomId'].notna().sum()
            print(f"   Records with cardKingdomId: {ck_id_count:,}")
            
            # Show some examples
            ck_samples = df[df['cardKingdomId'].notna()]['cardKingdomId'].head(5).tolist()
            print(f"   Sample cardKingdomIds: {ck_samples}")
        else:
            print("   No cardKingdomId column found!")
            
        if 'cardKingdomFoilId' in df.columns:
            ck_foil_count = df['cardKingdomFoilId'].notna().sum()
            print(f"   Records with cardKingdomFoilId: {ck_foil_count:,}")
        
        print("\n✅ AllIdentifiers parsing test completed successfully!")
        return True
        
    except Exception as e:
        print(f"\n❌ Error during test: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_allidentifiers_parsing()