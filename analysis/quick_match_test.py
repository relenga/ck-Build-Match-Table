#!/usr/bin/env python3
"""
Quick test to get actual Card Kingdom buylist size and test match rate
"""

import json
import requests
import random

def load_ck_id_index():
    """Load AllIdentifiers.json and create CK ID index"""
    file_path = r"C:\Users\AiDev\Downloads\AllIdentifiers.json"
    
    print("Loading AllIdentifiers.json...")
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Create index by cardKingdomId
    ck_id_index = {}
    records = data['data']
    
    for uuid, record in records.items():
        identifiers = record.get('identifiers', {})
        
        ck_id = identifiers.get('cardKingdomId')
        ck_foil_id = identifiers.get('cardKingdomFoilId')
        
        if ck_id:
            ck_id_index[str(ck_id)] = record
        if ck_foil_id:
            ck_id_index[str(ck_foil_id)] = record
    
    print(f"Created index with {len(ck_id_index):,} Card Kingdom IDs")
    return ck_id_index

def get_real_buylist():
    """Get the actual Card Kingdom buylist"""
    print("Fetching Card Kingdom buylist...")
    
    try:
        url = "https://api.cardkingdom.com/api/pricelist"
        response = requests.get(url, timeout=60)
        
        if response.status_code == 200:
            # Parse JSON directly
            data = response.json()
            buylist = data['data']
            print(f"✅ Successfully loaded {len(buylist):,} buylist records")
            return buylist
        else:
            print(f"❌ HTTP {response.status_code}")
            return None
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def test_match_rate(buylist, ck_id_index, sample_size=2000):
    """Test actual match rate with real data"""
    print(f"\n=== TESTING MATCH RATE ===")
    
    # Take random sample
    sample = random.sample(buylist, min(sample_size, len(buylist)))
    print(f"Testing {len(sample):,} random records...")
    
    matches = 0
    examples = []
    
    for record in sample:
        ck_id = str(record['id'])
        
        if ck_id in ck_id_index:
            matches += 1
            
            if len(examples) < 5:
                mtgjson_record = ck_id_index[ck_id]
                identifiers = mtgjson_record.get('identifiers', {})
                
                examples.append({
                    'ck_id': ck_id,
                    'ck_name': record['name'],
                    'mtgjson_name': mtgjson_record.get('name'),
                    'tcgplayer_id': identifiers.get('tcgplayerProductId'),
                    'set_code': mtgjson_record.get('setCode')
                })
    
    match_rate = (matches / len(sample)) * 100
    
    print(f"\n=== RESULTS ===")
    print(f"Sample tested: {len(sample):,}")
    print(f"Matches found: {matches:,}")
    print(f"Match rate: {match_rate:.1f}%")
    
    # Show examples
    if examples:
        print(f"\n=== SUCCESSFUL MATCHES ===")
        for ex in examples:
            print(f"CK {ex['ck_id']}: {ex['ck_name']} → TCG {ex['tcgplayer_id']}")
    
    # Estimate full coverage
    estimated_total_matches = int(len(buylist) * (match_rate / 100))
    
    print(f"\n=== ESTIMATED FULL COVERAGE ===")
    print(f"Total buylist records: {len(buylist):,}")
    print(f"Estimated matches: {estimated_total_matches:,}")
    print(f"Estimated coverage: {match_rate:.1f}%")
    
    return match_rate

def main():
    print("=== REAL CARD KINGDOM BUYLIST MATCH TEST ===")
    
    # Load MTGJSON index
    ck_id_index = load_ck_id_index()
    
    # Get real buylist
    buylist = get_real_buylist()
    if not buylist:
        return
    
    # Test match rate
    match_rate = test_match_rate(buylist, ck_id_index)
    
    # Final recommendation
    print(f"\n=== FINAL ASSESSMENT ===")
    if match_rate >= 60:
        print(f"✅ EXCELLENT! {match_rate:.1f}% match rate")
        print("   AllIdentifiers.json approach is highly viable")
    elif match_rate >= 40:
        print(f"✅ GOOD! {match_rate:.1f}% match rate")
        print("   AllIdentifiers.json approach should work well")
    elif match_rate >= 20:
        print(f"⚠️  MODERATE. {match_rate:.1f}% match rate")
        print("   Consider hybrid approach")
    else:
        print(f"❌ LOW. {match_rate:.1f}% match rate")
        print("   May need different approach")

if __name__ == "__main__":
    main()