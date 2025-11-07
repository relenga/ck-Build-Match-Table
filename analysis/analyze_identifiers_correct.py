#!/usr/bin/env python3
"""
Correct analysis of MTGJSON AllIdentifiers.json - data is keyed by UUID
"""

import json

def analyze_identifiers_correct():
    """Analyze AllIdentifiers.json understanding it's keyed by UUID"""
    file_path = r"C:\Users\AiDev\Downloads\AllIdentifiers.json"
    
    try:
        print("Loading AllIdentifiers.json...")
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        print(f"File loaded successfully")
        
        # Get the data dictionary (keyed by UUID)
        records = data['data']
        print(f"Total records: {len(records):,}")
        
        # Look at structure of first few records
        print(f"\n=== ANALYZING STRUCTURE ===")
        sample_uuid = next(iter(records.keys()))
        sample_record = records[sample_uuid]
        
        print(f"Sample UUID: {sample_uuid}")
        print(f"Sample record fields:")
        for key in sorted(sample_record.keys()):
            print(f"  {key}")
        
        # Check if identifiers field exists
        if 'identifiers' in sample_record:
            identifiers = sample_record['identifiers']
            print(f"\nIdentifiers in sample record:")
            for id_type, id_value in identifiers.items():
                print(f"  {id_type}: {id_value}")
        
        # Count records with the IDs we need
        print(f"\n=== SEARCHING FOR CARD KINGDOM AND TCGPLAYER IDs ===")
        
        cards_with_ck_id = 0
        cards_with_tcg_id = 0
        cards_with_both = 0
        sample_both = []
        
        processed = 0
        for uuid, record in records.items():
            processed += 1
            if processed % 10000 == 0:
                print(f"Processed {processed:,} records...")
            
            identifiers = record.get('identifiers', {})
            
            has_ck = 'cardKingdomId' in identifiers and identifiers['cardKingdomId']
            has_tcg = 'tcgplayerProductId' in identifiers and identifiers['tcgplayerProductId']
            
            if has_ck:
                cards_with_ck_id += 1
            
            if has_tcg:
                cards_with_tcg_id += 1
            
            if has_ck and has_tcg:
                cards_with_both += 1
                
                if len(sample_both) < 10:
                    sample_both.append({
                        'uuid': uuid,
                        'name': record.get('name', 'N/A'),
                        'cardKingdomId': identifiers['cardKingdomId'],
                        'tcgplayerProductId': identifiers['tcgplayerProductId'],
                        'setCode': record.get('setCode', 'N/A')
                    })
        
        print(f"\n=== RESULTS ===")
        print(f"Total records: {len(records):,}")
        print(f"Records with cardKingdomId: {cards_with_ck_id:,} ({cards_with_ck_id/len(records)*100:.1f}%)")
        print(f"Records with tcgplayerProductId: {cards_with_tcg_id:,} ({cards_with_tcg_id/len(records)*100:.1f}%)")
        print(f"Records with BOTH IDs: {cards_with_both:,} ({cards_with_both/len(records)*100:.1f}%)")
        
        if sample_both:
            print(f"\n=== SAMPLE CARDS WITH BOTH IDs ===")
            for i, card in enumerate(sample_both):
                print(f"\nCard {i+1}:")
                print(f"  Name: {card['name']}")
                print(f"  Set: {card['setCode']}")
                print(f"  UUID: {card['uuid']}")
                print(f"  Card Kingdom ID: {card['cardKingdomId']}")
                print(f"  TCGPlayer Product ID: {card['tcgplayerProductId']}")
        
        if cards_with_both > 0:
            print(f"\n🎉 SUCCESS! Found {cards_with_both:,} records with both CardKingdomId and TcgplayerProductId!")
            print(f"This means we can use AllIdentifiers.json for the mapping we need!")
            print(f"No need for individual set files or complex edition mapping!")
            
            return True
        else:
            print(f"\n❌ No records found with both identifiers.")
            return False
            
    except Exception as e:
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    print("=== MTGJSON AllIdentifiers Complete Analysis ===")
    success = analyze_identifiers_correct()
    
    if success:
        print(f"\n✅ PERFECT! AllIdentifiers.json is exactly what we need!")
        print(f"Simple approach:")
        print(f"1. Load AllIdentifiers.json once")
        print(f"2. For each Card Kingdom buylist ID, search for matching cardKingdomId")
        print(f"3. Extract the tcgplayerProductId")
        print(f"4. Done!")
    else:
        print(f"\n❌ AllIdentifiers.json doesn't contain the mapping data we need.")