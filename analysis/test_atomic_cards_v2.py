#!/usr/bin/env python3
"""
Updated test to explore AtomicCards structure and find real Card Kingdom IDs.
"""

import requests
import json
import pandas as pd
from datetime import datetime
import os
import gzip
from io import BytesIO

def download_atomic_cards():
    """Download and decompress MTGJSON AtomicCards.json"""
    print("Downloading MTGJSON AtomicCards.json.gz...")
    
    url = "https://mtgjson.com/api/v5/AtomicCards.json.gz"
    
    # Use session with headers to avoid 403 errors
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    })
    
    try:
        response = session.get(url, timeout=60)
        response.raise_for_status()
        
        print(f"Downloaded {len(response.content)} bytes")
        
        # Decompress gzip content
        print("Decompressing...")
        with gzip.GzipFile(fileobj=BytesIO(response.content)) as gz_file:
            json_content = gz_file.read().decode('utf-8')
            
        print("Parsing JSON...")
        atomic_cards = json.loads(json_content)
        
        print(f"Loaded {len(atomic_cards['data'])} unique cards")
        return atomic_cards['data']
        
    except Exception as e:
        print(f"Error downloading AtomicCards: {e}")
        return None

def explore_card_kingdom_ids(atomic_cards, limit=10):
    """Find actual Card Kingdom IDs in the MTGJSON data"""
    print(f"Exploring first {limit} cards with Card Kingdom IDs...")
    
    found_ids = []
    cards_checked = 0
    
    for card_name, card_printings in atomic_cards.items():
        for printing in card_printings:
            cards_checked += 1
            identifiers = printing.get('identifiers', {})
            
            ck_id = identifiers.get('cardKingdomId')
            ck_foil_id = identifiers.get('cardKingdomFoilId')
            
            if ck_id or ck_foil_id:
                found_ids.append({
                    'card_name': card_name,
                    'cardKingdomId': ck_id,
                    'cardKingdomFoilId': ck_foil_id,
                    'tcgplayerProductId': identifiers.get('tcgplayerProductId'),
                    'setCode': printing.get('setCode'),
                    'name': printing.get('name'),
                    'rarity': printing.get('rarity')
                })
                
                if len(found_ids) >= limit:
                    break
        
        if len(found_ids) >= limit:
            break
    
    print(f"Found {len(found_ids)} cards with Card Kingdom IDs (checked {cards_checked} cards)")
    return found_ids

def create_test_buylist(ck_cards):
    """Create a test buylist using real Card Kingdom IDs"""
    print("Creating test buylist with real Card Kingdom IDs...")
    
    test_buylist = []
    for i, ck_card in enumerate(ck_cards[:5]):  # Use first 5
        # Use the cardKingdomId if available, otherwise cardKingdomFoilId
        ck_id = ck_card['cardKingdomId'] or ck_card['cardKingdomFoilId']
        
        test_buylist.append({
            'id': int(ck_id) if ck_id else 99999 + i,
            'name': ck_card['name'],
            'edition': ck_card['setCode'],
            'rarity': ck_card['rarity'],
            'price': 10.0 + i * 5.0,  # Fake prices
            'quantity': 1 + i,
            'foil': ck_card['cardKingdomFoilId'] is not None,
            'number': '',
            'type': '',
            'image': ''
        })
    
    return pd.DataFrame(test_buylist)

def find_card_by_ck_id(atomic_cards, ck_id):
    """Search AtomicCards for a card with the given Card Kingdom ID"""
    print(f"Searching for Card Kingdom ID: {ck_id}")
    
    for card_name, card_printings in atomic_cards.items():
        for printing in card_printings:
            identifiers = printing.get('identifiers', {})
            
            # Check both cardKingdomId and cardKingdomFoilId
            if (identifiers.get('cardKingdomId') == str(ck_id) or 
                identifiers.get('cardKingdomFoilId') == str(ck_id)):
                
                print(f"✅ Found match! Card: {card_name}")
                return printing
    
    print(f"❌ No match found for Card Kingdom ID: {ck_id}")
    return None

def extract_mapping_fields(ck_row, mtgjson_card):
    """Extract all fields needed for the mapping table"""
    current_time = datetime.now().isoformat()
    
    # Card Kingdom fields (from buylist)
    mapping_row = {
        'CkId': ck_row['id'],
        'CkName': ck_row['name'],
        'CkEdition': ck_row['edition'],
        'CkRarity': ck_row['rarity'],
        'CkPrice': ck_row['price'],
        'CkQuantity': ck_row['quantity'],
        'CkFoil': 1 if ck_row['foil'] else 0,
        'CkNumber': ck_row['number'],
        'CkType': ck_row['type'],
        'CkImage': ck_row['image'],
    }
    
    if mtgjson_card:
        # MTGJSON scalar fields
        mapping_row.update({
            'Uuid': mtgjson_card.get('uuid'),
            'Name': mtgjson_card.get('name'),
            'SetCode': mtgjson_card.get('setCode'),
            'SetName': mtgjson_card.get('setName'),
            'CollectorNumber': mtgjson_card.get('number'),
            'Rarity': mtgjson_card.get('rarity'),
            'TypeLine': mtgjson_card.get('type'),
            'ManaCost': mtgjson_card.get('manaCost'),
            'ConvertedManaCost': mtgjson_card.get('convertedManaCost'),
            'OracleText': mtgjson_card.get('text'),
            'Layout': mtgjson_card.get('layout'),
            'Artist': mtgjson_card.get('artist'),
            'ReleaseDate': mtgjson_card.get('releaseDate'),
            'FrameVersion': mtgjson_card.get('frameVersion'),
            'BorderColor': mtgjson_card.get('borderColor'),
        })
        
        # Flattened identifiers
        identifiers = mtgjson_card.get('identifiers', {})
        mapping_row.update({
            'TcgplayerProductId': identifiers.get('tcgplayerProductId'),
            'CardKingdomId': identifiers.get('cardKingdomId'),
            'CardKingdomFoilId': identifiers.get('cardKingdomFoilId'),
            'McmId': identifiers.get('mcmId'),
            'McmMetaId': identifiers.get('mcmMetaId'),
            'MultiverseId': identifiers.get('multiverseId'),
            'ScryfallId': identifiers.get('scryfallId'),
            'ScryfallOracleId': identifiers.get('scryfallOracleId'),
            'MtgoId': identifiers.get('mtgoId'),
            'MtgArenaId': identifiers.get('mtgArenaId'),
        })
    else:
        # Fill with None for missing MTGJSON data
        mtgjson_fields = [
            'Uuid', 'Name', 'SetCode', 'SetName', 'CollectorNumber', 'Rarity',
            'TypeLine', 'ManaCost', 'ConvertedManaCost', 'OracleText', 'Layout',
            'Artist', 'ReleaseDate', 'FrameVersion', 'BorderColor',
            'TcgplayerProductId', 'CardKingdomId', 'CardKingdomFoilId',
            'McmId', 'McmMetaId', 'MultiverseId', 'ScryfallId', 'ScryfallOracleId',
            'MtgoId', 'MtgArenaId'
        ]
        for field in mtgjson_fields:
            mapping_row[field] = None
    
    # Audit fields
    mapping_row.update({
        'Source': 'CK_BUYLIST',
        'CreateDate': current_time,
        'UpdateDate': current_time
    })
    
    return mapping_row

def main():
    print("=== MTGJSON AtomicCards Enhanced Mapping Test ===\n")
    
    # Step 1: Download AtomicCards
    atomic_cards = download_atomic_cards()
    if not atomic_cards:
        print("Failed to download AtomicCards. Exiting.")
        return
    
    print("\n" + "="*50)
    
    # Step 2: Explore actual Card Kingdom IDs
    ck_cards = explore_card_kingdom_ids(atomic_cards, 10)
    
    if not ck_cards:
        print("No Card Kingdom IDs found in MTGJSON data!")
        return
    
    print("\nFound Card Kingdom IDs:")
    for i, card in enumerate(ck_cards):
        print(f"{i+1}. {card['name']} ({card['setCode']}) - CK ID: {card['cardKingdomId']}, Foil ID: {card['cardKingdomFoilId']}")
    
    print("\n" + "="*50)
    
    # Step 3: Create test buylist with real IDs
    buylist_df = create_test_buylist(ck_cards)
    print(f"Test buylist created with {len(buylist_df)} rows")
    print(buylist_df)
    
    print("\n" + "="*50)
    
    # Step 4: Test mapping for each buylist item
    mapping_results = []
    
    for _, ck_row in buylist_df.iterrows():
        print(f"\nTesting Card Kingdom ID: {ck_row['id']} ({ck_row['name']})")
        
        # Find matching MTGJSON card
        mtgjson_card = find_card_by_ck_id(atomic_cards, ck_row['id'])
        
        # Extract mapping fields
        mapping_row = extract_mapping_fields(ck_row, mtgjson_card)
        mapping_results.append(mapping_row)
        
        if mtgjson_card:
            print(f"   TcgplayerProductId: {mapping_row['TcgplayerProductId']}")
            print(f"   MTGJSON Name: {mapping_row['Name']}")
            print(f"   Set: {mapping_row['SetCode']} - {mapping_row['SetName']}")
        else:
            print("   Would be logged to error table")
    
    print("\n" + "="*50)
    print("FINAL MAPPING RESULTS:")
    print("="*50)
    
    # Create DataFrame from results
    mapping_df = pd.DataFrame(mapping_results)
    
    # Show key columns
    display_cols = ['CkId', 'CkName', 'TcgplayerProductId', 'CardKingdomId', 'SetCode', 'Name']
    available_cols = [col for col in display_cols if col in mapping_df.columns]
    
    print(mapping_df[available_cols].to_string(index=False))
    
    # Save to CSV for inspection
    output_file = "atomic_cards_test_results_v2.csv"
    mapping_df.to_csv(output_file, index=False)
    print(f"\nFull results saved to: {output_file}")
    
    # Summary
    successful_matches = mapping_df['TcgplayerProductId'].notna().sum()
    total_records = len(mapping_df)
    
    print(f"\nSUMMARY:")
    print(f"  Total records processed: {total_records}")
    print(f"  Successful matches: {successful_matches}")
    print(f"  Match rate: {successful_matches/total_records*100:.1f}%")
    
    if successful_matches > 0:
        print(f"\n🎉 SUCCESS! The AtomicCards.json approach works!")
        print(f"   We can map Card Kingdom IDs → TcgplayerProductIds")
        print(f"   Ready to implement the full solution!")

if __name__ == "__main__":
    main()