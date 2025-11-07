#!/usr/bin/env python3
"""
Simple analysis of MTGJSON AllIdentifiers.json for Card Kingdom and TCGPlayer IDs.
"""

import json

def analyze_identifiers():
    """Analyze AllIdentifiers.json for CardKingdomId and TcgplayerProductId"""
    file_path = r"C:\Users\AiDev\Downloads\AllIdentifiers.json"
    
    print("Loading AllIdentifiers.json...")
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        print(f"File loaded successfully")
        
        # Get the data array
        if 'data' in data:
            records = data['data']
        else:
            records = data
        
        print(f"Total records: {len(records):,}")
        
        # Analyze first few records to understand structure
        print(f"\n=== SAMPLE RECORD STRUCTURE ===")
        if records:
            sample = records[0]
            print("Fields in first record:")
            for key in sample.keys():
                print(f"  {key}")
        
        # Count cards with the identifiers we need
        cards_with_ck_id = 0
        cards_with_tcg_id = 0
        cards_with_both = 0
        
        sample_both = []
        
        print(f"\n=== ANALYZING IDENTIFIERS ===")
        
        for i, record in enumerate(records):
            if i % 10000 == 0:
                print(f"Processed {i:,} records...")
            
            has_ck = 'cardKingdomId' in record and record['cardKingdomId']
            has_tcg = 'tcgplayerProductId' in record and record['tcgplayerProductId']
            
            if has_ck:
                cards_with_ck_id += 1
            
            if has_tcg:
                cards_with_tcg_id += 1
            
            if has_ck and has_tcg:
                cards_with_both += 1
                
                # Save some samples
                if len(sample_both) < 10:
                    sample_both.append({
                        'uuid': record.get('uuid', 'N/A'),
                        'cardKingdomId': record['cardKingdomId'],
                        'tcgplayerProductId': record['tcgplayerProductId']
                    })
        
        print(f"\n=== RESULTS ===")
        print(f"Total records: {len(records):,}")
        print(f"Records with cardKingdomId: {cards_with_ck_id:,} ({cards_with_ck_id/len(records)*100:.1f}%)")
        print(f"Records with tcgplayerProductId: {cards_with_tcg_id:,} ({cards_with_tcg_id/len(records)*100:.1f}%)")
        print(f"Records with BOTH IDs: {cards_with_both:,} ({cards_with_both/len(records)*100:.1f}%)")
        
        if sample_both:
            print(f"\n=== SAMPLE CARDS WITH BOTH IDs ===")
            for i, card in enumerate(sample_both):
                print(f"Sample {i+1}:")
                print(f"  UUID: {card['uuid']}")
                print(f"  Card Kingdom ID: {card['cardKingdomId']}")
                print(f"  TCGPlayer Product ID: {card['tcgplayerProductId']}")
        
        if cards_with_both > 0:
            print(f"\n🎉 SUCCESS! Found {cards_with_both:,} records with both CardKingdomId and TcgplayerProductId!")
            print(f"This means AllIdentifiers.json DOES contain the mapping we need!")
            
            return True
        else:
            print(f"\n❌ No records found with both identifiers.")
            return False
            
    except FileNotFoundError:
        print(f"File not found: {file_path}")
        print("Please ensure AllIdentifiers.json is in your Downloads folder")
        return False
    except Exception as e:
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    print("=== MTGJSON AllIdentifiers Quick Analysis ===")
    success = analyze_identifiers()
    
    if success:
        print(f"\n✅ CONCLUSION: We can use AllIdentifiers.json for Card Kingdom → TCGPlayer mapping!")
    else:
        print(f"\n❌ CONCLUSION: AllIdentifiers.json doesn't have the mapping we need.")