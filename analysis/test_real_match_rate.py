#!/usr/bin/env python3
"""
Test real match rate between Card Kingdom buylist and MTGJSON AllIdentifiers.json
"""

import json
import requests

def load_all_identifiers():
    """Load AllIdentifiers.json and create CK ID index"""
    file_path = r"C:\Users\AiDev\Downloads\AllIdentifiers.json"
    
    print("Loading AllIdentifiers.json...")
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Create index by cardKingdomId for fast lookup
        ck_id_index = {}
        records = data['data']
        
        print(f"Creating Card Kingdom ID index from {len(records):,} records...")
        
        for uuid, record in records.items():
            identifiers = record.get('identifiers', {})
            
            # Index both regular and foil Card Kingdom IDs
            ck_id = identifiers.get('cardKingdomId')
            ck_foil_id = identifiers.get('cardKingdomFoilId')
            
            if ck_id:
                ck_id_index[str(ck_id)] = {
                    'uuid': uuid,
                    'record': record,
                    'type': 'regular'
                }
            
            if ck_foil_id:
                ck_id_index[str(ck_foil_id)] = {
                    'uuid': uuid,
                    'record': record,
                    'type': 'foil'
                }
        
        print(f"Created index with {len(ck_id_index):,} Card Kingdom IDs")
        return ck_id_index
        
    except Exception as e:
        print(f"Error loading AllIdentifiers.json: {e}")
        return None

def get_buylist_sample():
    """Get a sample of Card Kingdom buylist data"""
    print("Fetching Card Kingdom buylist sample...")
    
    try:
        # Try to get buylist from your running server first
        response = requests.get('http://localhost:5000/api/buylist-data', timeout=5)
        if response.status_code == 200:
            data = response.json()
            buylist = data['data']
            print(f"Got {len(buylist):,} records from running server")
            return buylist
        else:
            print(f"Server returned {response.status_code}")
    except Exception as e:
        print(f"Server not available ({e}), trying direct Card Kingdom API...")
    
    # Fallback to direct Card Kingdom API
    try:
        ck_url = "https://api.cardkingdom.com/api/pricelist"
        response = requests.get(ck_url, timeout=30)
        if response.status_code == 200:
            # Parse JSONP response
            content = response.text
            if content.startswith('callback(') and content.endswith(');'):
                json_str = content[9:-2]  # Remove callback() wrapper
                data = json.loads(json_str)
                buylist = data['data']
                print(f"Got {len(buylist):,} records from Card Kingdom API")
                return buylist
    except Exception as e:
        print(f"Error fetching from Card Kingdom: {e}")
    
    # If all else fails, create test data
    print("Using test data...")
    return [
        {"id": 26107, "name": "Goblin King", "edition": "3ED"},
        {"id": 185736, "name": "Caravan Vigil", "edition": "ISD"},
        {"id": 225569, "name": "Rule of Law", "edition": "M20"}
    ]

def test_match_rate(buylist, ck_id_index, sample_size=1000):
    """Test the actual match rate"""
    print(f"\n=== TESTING MATCH RATE ===")
    
    # Take a sample for testing
    import random
    sample = random.sample(buylist, min(sample_size, len(buylist)))
    
    matches = 0
    no_matches = 0
    sample_matches = []
    sample_no_matches = []
    
    print(f"Testing {len(sample):,} random buylist records...")
    
    for record in sample:
        ck_id = str(record['id'])
        
        if ck_id in ck_id_index:
            matches += 1
            mtgjson_record = ck_id_index[ck_id]['record']
            identifiers = mtgjson_record.get('identifiers', {})
            
            if len(sample_matches) < 5:
                sample_matches.append({
                    'ck_id': ck_id,
                    'ck_name': record['name'],
                    'mtgjson_name': mtgjson_record.get('name', 'N/A'),
                    'tcgplayer_id': identifiers.get('tcgplayerProductId', 'N/A'),
                    'set_code': mtgjson_record.get('setCode', 'N/A')
                })
        else:
            no_matches += 1
            if len(sample_no_matches) < 5:
                sample_no_matches.append({
                    'ck_id': ck_id,
                    'ck_name': record['name'],
                    'ck_edition': record.get('edition', 'N/A')
                })
    
    match_rate = matches / len(sample) * 100
    
    print(f"\n=== RESULTS ===")
    print(f"Sample size: {len(sample):,}")
    print(f"Matches found: {matches:,}")
    print(f"No matches: {no_matches:,}")
    print(f"Match rate: {match_rate:.1f}%")
    
    if sample_matches:
        print(f"\n=== SUCCESSFUL MATCHES ===")
        for match in sample_matches:
            print(f"CK ID {match['ck_id']}: {match['ck_name']} → TCGPlayer ID {match['tcgplayer_id']}")
            print(f"  MTGJSON: {match['mtgjson_name']} ({match['set_code']})")
    
    if sample_no_matches:
        print(f"\n=== NO MATCHES FOUND ===")
        for no_match in sample_no_matches:
            print(f"CK ID {no_match['ck_id']}: {no_match['ck_name']} ({no_match['ck_edition']})")
    
    return match_rate, matches, len(sample)

def estimate_full_coverage(buylist_size, match_rate):
    """Estimate coverage for full buylist"""
    estimated_matches = int(buylist_size * (match_rate / 100))
    
    print(f"\n=== ESTIMATED FULL COVERAGE ===")
    print(f"Your buylist size: {buylist_size:,} records")
    print(f"Estimated matches: {estimated_matches:,} records")
    print(f"Estimated coverage: {match_rate:.1f}%")
    
    if match_rate >= 70:
        print(f"✅ EXCELLENT coverage! AllIdentifiers.json approach is viable")
    elif match_rate >= 50:
        print(f"✅ GOOD coverage! AllIdentifiers.json approach should work well")
    elif match_rate >= 30:
        print(f"⚠️  MODERATE coverage. Consider hybrid approach")
    else:
        print(f"❌ LOW coverage. May need different approach")

def main():
    print("=== CARD KINGDOM BUYLIST vs MTGJSON ALLIDENTIFIERS MATCH TEST ===")
    
    # Load AllIdentifiers and create index
    ck_id_index = load_all_identifiers()
    if not ck_id_index:
        print("Failed to load AllIdentifiers.json")
        return
    
    # Get buylist data
    buylist = get_buylist_sample()
    if not buylist:
        print("Failed to get buylist data")
        return
    
    print(f"Buylist loaded: {len(buylist):,} records")
    
    # Test match rate
    match_rate, matches, sample_size = test_match_rate(buylist, ck_id_index, 1000)
    
    # Estimate full coverage
    estimate_full_coverage(len(buylist), match_rate)
    
    # Recommendation
    print(f"\n=== RECOMMENDATION ===")
    if match_rate >= 60:
        print("✅ Use AllIdentifiers.json approach:")
        print("  1. Download AllIdentifiers.json once")
        print("  2. Create Card Kingdom ID index")
        print("  3. Loop through buylist, lookup CK ID → TCGPlayer ID")
        print("  4. High success rate expected!")
    else:
        print("⚠️  Consider hybrid approach:")
        print("  1. Try AllIdentifiers.json first")
        print("  2. For unmatched records, fall back to set-level MTGJSON calls")
        print("  3. This gives best of both worlds")

if __name__ == "__main__":
    main()