#!/usr/bin/env python3
"""
Focused exploration of MTGJSON AtomicCards to find TcgplayerProductId specifically.
"""

import requests
import json
import gzip
from io import BytesIO
from collections import Counter

def download_atomic_cards():
    """Download and decompress MTGJSON AtomicCards.json"""
    print("Downloading MTGJSON AtomicCards.json.gz...")
    
    url = "https://mtgjson.com/api/v5/AtomicCards.json.gz"
    
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    })
    
    try:
        response = session.get(url, timeout=60)
        response.raise_for_status()
        
        print(f"Downloaded {len(response.content)} bytes")
        
        with gzip.GzipFile(fileobj=BytesIO(response.content)) as gz_file:
            json_content = gz_file.read().decode('utf-8')
            
        print("Parsing JSON...")
        atomic_cards = json.loads(json_content)
        
        print(f"Loaded {len(atomic_cards['data'])} unique cards")
        return atomic_cards['data']
        
    except Exception as e:
        print(f"Error downloading AtomicCards: {e}")
        return None

def search_for_tcgplayer_ids(atomic_cards, sample_size=20):
    """Search specifically for TcgplayerProductId in AtomicCards"""
    print(f"\n=== SEARCHING FOR TCGPLAYER PRODUCT IDs ===")
    
    cards_with_tcg_id = []
    cards_checked = 0
    total_printings = 0
    
    for card_name, card_printings in atomic_cards.items():
        for printing in card_printings:
            total_printings += 1
            cards_checked += 1
            
            # Look for any field containing "tcg" or "Tcg" (case insensitive)
            for field_name, field_value in printing.items():
                if 'tcg' in field_name.lower():
                    print(f"Found TCG-related field: {field_name} = {field_value}")
            
            # Check specifically for identifiers
            identifiers = printing.get('identifiers', {})
            if identifiers:
                for id_type, id_value in identifiers.items():
                    if 'tcg' in id_type.lower() or 'product' in id_type.lower():
                        cards_with_tcg_id.append({
                            'card_name': card_name,
                            'id_type': id_type,
                            'id_value': id_value,
                            'printing': printing
                        })
                        print(f"✅ FOUND: {card_name} has {id_type}: {id_value}")
                        
                        if len(cards_with_tcg_id) >= sample_size:
                            break
            
            if len(cards_with_tcg_id) >= sample_size:
                break
        
        if len(cards_with_tcg_id) >= sample_size:
            break
    
    print(f"\nSearched {cards_checked} card printings")
    print(f"Found {len(cards_with_tcg_id)} cards with TCGPlayer-related identifiers")
    
    return cards_with_tcg_id

def explore_full_structure_sample(atomic_cards, num_cards=3):
    """Show complete structure of a few cards to understand the data format"""
    print(f"\n=== FULL STRUCTURE OF SAMPLE CARDS ===")
    
    count = 0
    for card_name, card_printings in atomic_cards.items():
        if count >= num_cards:
            break
            
        print(f"\nCard: {card_name}")
        print(f"Number of printings: {len(card_printings)}")
        
        for i, printing in enumerate(card_printings):
            print(f"\n  Printing {i+1}:")
            
            # Show all top-level fields
            for field_name, field_value in printing.items():
                if field_name == 'identifiers':
                    print(f"    {field_name}:")
                    if isinstance(field_value, dict):
                        for id_type, id_val in field_value.items():
                            print(f"      {id_type}: {id_val}")
                    else:
                        print(f"      {field_value}")
                else:
                    print(f"    {field_name}: {field_value}")
            
            if i >= 2:  # Show max 3 printings per card
                break
        
        count += 1

def main():
    print("=== MTGJSON AtomicCards TCGPlayer ID Search ===")
    
    atomic_cards = download_atomic_cards()
    if not atomic_cards:
        print("Failed to download AtomicCards. Exiting.")
        return
    
    # First, look at the complete structure
    explore_full_structure_sample(atomic_cards, 3)
    
    # Then search specifically for TCGPlayer IDs
    tcg_cards = search_for_tcgplayer_ids(atomic_cards, 20)
    
    if tcg_cards:
        print(f"\n🎉 SUCCESS! Found TcgplayerProductId in AtomicCards!")
        print(f"This means we CAN use the AtomicCards approach!")
        
        print(f"\n=== SAMPLE MAPPINGS ===")
        for card in tcg_cards[:5]:
            printing = card['printing']
            identifiers = printing.get('identifiers', {})
            print(f"Card: {card['card_name']}")
            print(f"  TcgplayerProductId: {card['id_value']}")
            print(f"  Other identifiers: {list(identifiers.keys())}")
    else:
        print(f"\n❌ No TcgplayerProductId found in AtomicCards")
        print(f"We would need to use the individual set files approach")

if __name__ == "__main__":
    main()