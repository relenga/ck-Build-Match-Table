#!/usr/bin/env python3
"""
Test downloading a single MTGJSON set to see printing-level identifiers.
"""

import requests
import json

def test_single_set():
    """Download a single MTGJSON set to see the difference in data structure"""
    print("Testing individual set download vs AtomicCards...")
    
    # Try a small, recent set
    set_code = "4ED"  # Fourth Edition - should have identifiers
    url = f"https://mtgjson.com/api/v5/{set_code}.json"
    
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    })
    
    try:
        print(f"Downloading {set_code}.json...")
        response = session.get(url, timeout=30)
        response.raise_for_status()
        
        set_data = response.json()
        
        print(f"Set: {set_data['data']['name']} ({set_data['data']['code']})")
        print(f"Cards in set: {len(set_data['data']['cards'])}")
        
        # Look at first few cards
        print(f"\n=== SAMPLE CARDS FROM {set_code} ===")
        
        cards_with_ck_id = 0
        cards_with_tcg_id = 0
        total_cards = 0
        
        for i, card in enumerate(set_data['data']['cards'][:10]):
            total_cards += 1
            print(f"\nCard {i+1}: {card['name']}")
            
            identifiers = card.get('identifiers', {})
            if identifiers:
                print("  Identifiers:")
                for id_type, id_value in identifiers.items():
                    print(f"    {id_type}: {id_value}")
                    
                    if id_type == 'cardKingdomId':
                        cards_with_ck_id += 1
                    elif id_type == 'tcgplayerProductId':
                        cards_with_tcg_id += 1
            else:
                print("  No identifiers")
        
        print(f"\n=== IDENTIFIER STATISTICS ===")
        print(f"Cards with Card Kingdom ID: {cards_with_ck_id}/{total_cards}")
        print(f"Cards with TCGPlayer ID: {cards_with_tcg_id}/{total_cards}")
        
        # Check a newer set too
        print(f"\n{'='*50}")
        test_newer_set()
        
    except Exception as e:
        print(f"Error: {e}")

def test_newer_set():
    """Test a newer set that's more likely to have modern identifiers"""
    set_code = "BLB"  # Bloomburrow - recent set
    url = f"https://mtgjson.com/api/v5/{set_code}.json"
    
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    })
    
    try:
        print(f"Testing newer set: {set_code}")
        response = session.get(url, timeout=30)
        response.raise_for_status()
        
        set_data = response.json()
        
        print(f"Set: {set_data['data']['name']} ({set_data['data']['code']})")
        print(f"Cards in set: {len(set_data['data']['cards'])}")
        
        # Look for identifiers
        cards_with_ck_id = 0
        cards_with_tcg_id = 0
        sample_cards = []
        
        for card in set_data['data']['cards'][:50]:  # Check first 50
            identifiers = card.get('identifiers', {})
            
            if 'cardKingdomId' in identifiers:
                cards_with_ck_id += 1
                if len(sample_cards) < 3:
                    sample_cards.append(card)
            
            if 'tcgplayerProductId' in identifiers:
                cards_with_tcg_id += 1
        
        print(f"Cards with Card Kingdom ID: {cards_with_ck_id}/50 (first 50 checked)")
        print(f"Cards with TCGPlayer ID: {cards_with_tcg_id}/50 (first 50 checked)")
        
        if sample_cards:
            print(f"\n=== SAMPLE CARDS WITH CARD KINGDOM IDs ===")
            for card in sample_cards:
                print(f"Name: {card['name']}")
                identifiers = card['identifiers']
                print(f"  Card Kingdom ID: {identifiers.get('cardKingdomId')}")
                print(f"  TCGPlayer ID: {identifiers.get('tcgplayerProductId')}")
                print(f"  Set: {card['setCode']}")
        
    except Exception as e:
        print(f"Error with {set_code}: {e}")

if __name__ == "__main__":
    test_single_set()