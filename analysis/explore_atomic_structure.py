#!/usr/bin/env python3
"""
Explore MTGJSON AtomicCards structure to understand available identifiers.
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

def explore_structure(atomic_cards, sample_size=5):
    """Explore the structure of AtomicCards data"""
    print(f"\n=== EXPLORING ATOMIC CARDS STRUCTURE ===")
    
    card_count = 0
    identifier_types = Counter()
    sample_cards = []
    
    for card_name, card_printings in atomic_cards.items():
        for printing in card_printings:
            card_count += 1
            
            # Collect identifier types
            identifiers = printing.get('identifiers', {})
            for id_type in identifiers.keys():
                identifier_types[id_type] += 1
            
            # Save sample cards for inspection
            if len(sample_cards) < sample_size:
                sample_cards.append({
                    'card_name': card_name,
                    'printing': printing
                })
    
    print(f"Total card printings analyzed: {card_count}")
    print(f"\nAvailable identifier types:")
    for id_type, count in identifier_types.most_common():
        print(f"  {id_type}: {count} cards ({count/card_count*100:.1f}%)")
    
    print(f"\n=== SAMPLE CARD STRUCTURES ===")
    for i, sample in enumerate(sample_cards):
        print(f"\nSample {i+1}: {sample['card_name']}")
        printing = sample['printing']
        
        # Show main fields
        main_fields = ['name', 'setCode', 'setName', 'rarity', 'type', 'uuid']
        print("  Main fields:")
        for field in main_fields:
            if field in printing:
                print(f"    {field}: {printing[field]}")
        
        # Show identifiers
        identifiers = printing.get('identifiers', {})
        if identifiers:
            print("  Identifiers:")
            for id_type, id_value in identifiers.items():
                print(f"    {id_type}: {id_value}")
        else:
            print("  No identifiers found")

def main():
    print("=== MTGJSON AtomicCards Structure Explorer ===")
    
    atomic_cards = download_atomic_cards()
    if not atomic_cards:
        print("Failed to download AtomicCards. Exiting.")
        return
    
    explore_structure(atomic_cards, sample_size=10)

if __name__ == "__main__":
    main()