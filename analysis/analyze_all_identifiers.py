#!/usr/bin/env python3
"""
Analyze MTGJSON AllIdentifiers.json to find Card Kingdom IDs and English cards.
"""

import json
import pandas as pd
from collections import Counter

def analyze_all_identifiers():
    """Analyze the AllIdentifiers.json file for Card Kingdom IDs"""
    file_path = r"C:\Users\AiDev\Downloads\AllIdentifiers.json"
    
    print("Loading AllIdentifiers.json...")
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        print(f"File loaded successfully")
        
        # Check the structure
        if 'data' in data:
            identifiers = data['data']
            print(f"Found {len(identifiers)} identifier records")
        else:
            identifiers = data
            print(f"Found {len(identifiers)} identifier records (no 'data' wrapper)")
        
        # Analyze the structure
        print(f"\n=== STRUCTURE ANALYSIS ===")
        if identifiers:
            sample_record = identifiers[0]
            print("Sample record structure:")
            for key, value in sample_record.items():
                print(f"  {key}: {type(value)} = {value}")
        
        # Count various identifiers
        print(f"\n=== IDENTIFIER STATISTICS ===")
        
        total_records = len(identifiers)
        cards_with_ck_id = 0
        cards_with_tcg_id = 0
        english_cards = 0
        english_with_ck_id = 0
        english_with_tcg_id = 0
        
        # Sample cards for inspection
        sample_ck_cards = []
        
        for record in identifiers:
            # Check if it's English (no Japanese condition mentioned)
            is_english = True
            
            # Look for language indicators
            if 'language' in record:
                is_english = record['language'].lower() in ['en', 'english', '']
            
            # Also check other fields for Japanese indicators
            record_str = str(record).lower()
            if 'japanese' in record_str or 'jp' in record_str:
                is_english = False
            
            if is_english:
                english_cards += 1
            
            # Check for Card Kingdom ID
            has_ck_id = 'cardKingdomId' in record and record['cardKingdomId']
            if has_ck_id:
                cards_with_ck_id += 1
                if is_english:
                    english_with_ck_id += 1
                    if len(sample_ck_cards) < 10:
                        sample_ck_cards.append(record)
            
            # Check for TCGPlayer ID
            has_tcg_id = 'tcgplayerProductId' in record and record['tcgplayerProductId']
            if has_tcg_id:
                cards_with_tcg_id += 1
                if is_english:
                    english_with_tcg_id += 1
        
        print(f"Total records: {total_records:,}")
        print(f"English cards: {english_cards:,} ({english_cards/total_records*100:.1f}%)")
        print(f"Cards with Card Kingdom ID: {cards_with_ck_id:,} ({cards_with_ck_id/total_records*100:.1f}%)")
        print(f"Cards with TCGPlayer ID: {cards_with_tcg_id:,} ({cards_with_tcg_id/total_records*100:.1f}%)")
        print(f"English cards with Card Kingdom ID: {english_with_ck_id:,} ({english_with_ck_id/english_cards*100:.1f}% of English)")
        print(f"English cards with TCGPlayer ID: {english_with_tcg_id:,} ({english_with_tcg_id/english_cards*100:.1f}% of English)")
        
        if sample_ck_cards:
            print(f"\n=== SAMPLE CARDS WITH CARD KINGDOM IDs ===")
            for i, card in enumerate(sample_ck_cards[:5]):
                print(f"\nSample {i+1}:")
                for key, value in card.items():
                    print(f"  {key}: {value}")
        
        # Check for both CK and TCG IDs
        both_ids = 0
        english_both_ids = 0
        sample_both = []
        
        for record in identifiers:
            has_ck = 'cardKingdomId' in record and record['cardKingdomId']
            has_tcg = 'tcgplayerProductId' in record and record['tcgplayerProductId']
            
            if has_ck and has_tcg:
                both_ids += 1
                
                # Check if English
                is_english = True
                record_str = str(record).lower()
                if 'japanese' in record_str or 'jp' in record_str:
                    is_english = False
                elif 'language' in record and record['language'].lower() not in ['en', 'english', '']:
                    is_english = False
                
                if is_english:
                    english_both_ids += 1
                    if len(sample_both) < 5:
                        sample_both.append(record)
        
        print(f"\n=== CARDS WITH BOTH IDs ===")
        print(f"Cards with both CK and TCG IDs: {both_ids:,}")
        print(f"English cards with both IDs: {english_both_ids:,}")
        
        if sample_both:
            print(f"\n=== SAMPLE CARDS WITH BOTH IDs ===")
            for i, card in enumerate(sample_both):
                print(f"\nCard {i+1}:")
                print(f"  Card Kingdom ID: {card.get('cardKingdomId')}")
                print(f"  TCGPlayer ID: {card.get('tcgplayerProductId')}")
                print(f"  UUID: {card.get('uuid', 'N/A')}")
                if 'name' in card:
                    print(f"  Name: {card['name']}")
                if 'setCode' in card:
                    print(f"  Set: {card['setCode']}")
        
        # Check available fields
        print(f"\n=== AVAILABLE FIELDS ===")
        field_counts = Counter()
        for record in identifiers[:1000]:  # Sample first 1000
            for field in record.keys():
                field_counts[field] += 1
        
        print("Most common fields:")
        for field, count in field_counts.most_common():
            print(f"  {field}: {count}/1000 records ({count/10:.1f}%)")
        
        return {
            'total_records': total_records,
            'english_cards': english_cards,
            'english_with_ck_id': english_with_ck_id,
            'english_with_tcg_id': english_with_tcg_id,
            'english_both_ids': english_both_ids
        }
        
    except FileNotFoundError:
        print(f"File not found: {file_path}")
        print("Please make sure the AllIdentifiers.json file is in your Downloads folder")
        return None
    except Exception as e:
        print(f"Error analyzing file: {e}")
        return None

if __name__ == "__main__":
    print("=== MTGJSON AllIdentifiers Analysis ===")
    results = analyze_all_identifiers()
    
    if results:
        print(f"\n=== SUMMARY FOR CARD KINGDOM MAPPING ===")
        print(f"✅ English cards with Card Kingdom ID: {results['english_with_ck_id']:,}")
        print(f"✅ English cards with TCGPlayer ID: {results['english_with_tcg_id']:,}")
        print(f"✅ English cards with BOTH IDs: {results['english_both_ids']:,}")
        
        if results['english_both_ids'] > 0:
            print(f"\n🎉 SUCCESS! AllIdentifiers.json contains the mapping we need!")
            print(f"We can map Card Kingdom ID → TCGPlayer ID for {results['english_both_ids']:,} English cards")
        else:
            print(f"\n❌ No cards found with both Card Kingdom and TCGPlayer IDs")