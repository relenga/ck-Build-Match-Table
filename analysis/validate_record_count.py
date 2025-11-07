#!/usr/bin/env python3
"""
Validate the actual number of records in Card Kingdom buylist
"""

import requests
import json
import time

def test_card_kingdom_endpoints():
    """Test different Card Kingdom endpoints to get buylist data"""
    
    print("Testing Card Kingdom Buylist Endpoints")
    print("=" * 50)
    
    # Different possible endpoints to try
    endpoints = [
        "https://www.cardkingdom.com/admin/buylist/stock_searches/commander_stock?callback=jQuery",
        "https://www.cardkingdom.com/admin/buylist/stock_searches/commander_stock",
        "https://api.cardkingdom.com/buylist",
        "https://www.cardkingdom.com/buylist/data",
        "https://www.cardkingdom.com/admin/buylist/stock_searches/all_stock?callback=jQuery",
        "https://www.cardkingdom.com/admin/buylist/stock_searches/all_stock"
    ]
    
    for i, url in enumerate(endpoints, 1):
        print(f"\n{i}. Testing: {url}")
        try:
            response = requests.get(url, timeout=15, headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            })
            
            print(f"   Status Code: {response.status_code}")
            
            if response.status_code == 200:
                content = response.text
                
                # Try to parse as JSONP
                if content.startswith('jQuery('):
                    json_str = content[7:-2]  # Remove 'jQuery(' and ');'
                    try:
                        data = json.loads(json_str)
                        record_count = len(data) if isinstance(data, list) else "Not a list"
                        print(f"   ✅ SUCCESS - JSONP format")
                        print(f"   Records found: {record_count:,}" if isinstance(record_count, int) else f"   Data type: {type(data)}")
                        
                        if isinstance(data, list) and len(data) > 0:
                            print(f"   Sample record: {data[0] if data else 'None'}")
                            return data
                            
                    except json.JSONDecodeError as e:
                        print(f"   ❌ JSONP parse error: {e}")
                
                # Try to parse as regular JSON
                else:
                    try:
                        data = json.loads(content)
                        record_count = len(data) if isinstance(data, list) else "Not a list"
                        print(f"   ✅ SUCCESS - JSON format")
                        print(f"   Records found: {record_count:,}" if isinstance(record_count, int) else f"   Data type: {type(data)}")
                        
                        if isinstance(data, list) and len(data) > 0:
                            print(f"   Sample record: {data[0] if data else 'None'}")
                            return data
                            
                    except json.JSONDecodeError:
                        print(f"   ❌ Not JSON - Content length: {len(content)}")
                        print(f"   First 200 chars: {content[:200]}")
            
            elif response.status_code == 403:
                print(f"   ❌ FORBIDDEN - Access denied")
            elif response.status_code == 404:
                print(f"   ❌ NOT FOUND")
            else:
                print(f"   ❌ ERROR - Status {response.status_code}")
                
        except requests.exceptions.Timeout:
            print(f"   ❌ TIMEOUT")
        except requests.exceptions.ConnectionError:
            print(f"   ❌ CONNECTION ERROR")
        except Exception as e:
            print(f"   ❌ ERROR: {e}")
        
        # Small delay between requests
        time.sleep(1)
    
    return None

def analyze_record_count(data):
    """Analyze the data to understand record structure"""
    
    if not data:
        print("\nNo data to analyze")
        return
    
    print(f"\n{'='*60}")
    print(f"BUYLIST DATA ANALYSIS")
    print(f"{'='*60}")
    
    total_records = len(data)
    print(f"Total records: {total_records:,}")
    
    # Determine if this is 1.4M or 144K
    if total_records > 1000000:
        print(f"📊 This appears to be the FULL buylist (~1.4M records)")
    elif total_records > 100000:
        print(f"📊 This appears to be a SUBSET (~100K+ records)")
    else:
        print(f"📊 This appears to be a SAMPLE or TEST dataset")
    
    # Sample first few records
    print(f"\nSample records:")
    for i, record in enumerate(data[:3]):
        print(f"  Record {i+1}: {record}")
    
    # Check for common fields
    if data and isinstance(data[0], dict):
        fields = list(data[0].keys())
        print(f"\nFields in records: {fields}")
        
        # Check for ID field to verify uniqueness
        if 'id' in fields:
            ids = [record.get('id') for record in data[:1000]]  # Check first 1000
            unique_ids = len(set(ids))
            print(f"\nID Analysis (first 1000 records):")
            print(f"  Total checked: {len(ids)}")
            print(f"  Unique IDs: {unique_ids}")
            print(f"  Duplicates: {len(ids) - unique_ids}")

def check_known_sources():
    """Check what we know about Card Kingdom data sources"""
    
    print(f"\n{'='*60}")
    print(f"KNOWN INFORMATION SOURCES")
    print(f"{'='*60}")
    
    print("Based on previous analysis:")
    print("• Card Kingdom has been mentioned to have ~1.4M records")
    print("• MTGJSON AllIdentifiers.json has 139,209 Card Kingdom IDs")
    print("• Your analysis found 81,792 records with both CK and TCG IDs")
    print("• The question is whether the buylist is actually 1.4M or 144K")
    
    print("\nPossible scenarios:")
    print("1. Full buylist = 1.4M records (all variants/conditions)")
    print("2. Commander subset = 144K records (popular format)")
    print("3. Available/active = 144K records (cards they're actually buying)")
    print("4. API limitation = 144K records (truncated response)")

if __name__ == "__main__":
    print("Card Kingdom Buylist Record Count Validation")
    print("=" * 60)
    
    # Try to get real data
    buylist_data = test_card_kingdom_endpoints()
    
    if buylist_data:
        analyze_record_count(buylist_data)
    else:
        print("\n❌ Could not access Card Kingdom buylist data directly")
        print("All endpoints returned errors or were blocked")
    
    check_known_sources()
    
    print(f"\n{'='*60}")
    print("RECOMMENDATIONS:")
    print("=" * 60)
    print("1. Try accessing via your Flask server if it has cached data")
    print("2. Check if Card Kingdom has different endpoints for different datasets")
    print("3. The 'commander_stock' endpoint might be a subset")
    print("4. Consider using a different approach to validate the count")