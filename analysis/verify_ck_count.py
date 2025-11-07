#!/usr/bin/env python3
"""
Test the actual Card Kingdom buylist URL used in your Flask app
"""

import requests
import json
import re

def test_actual_ck_url():
    """Test the URL that your Flask app actually uses"""
    
    print("Testing Card Kingdom Buylist - ACTUAL URL from your Flask app")
    print("=" * 70)
    
    url = "https://www.cardkingdom.com/json/buylist.jsonp"
    print(f"URL: {url}")
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Accept': 'application/javascript, */*;q=0.01',
        'Accept-Language': 'en-US,en;q=0.9',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        'Referer': 'https://www.cardkingdom.com/',
        'Origin': 'https://www.cardkingdom.com'
    }
    
    try:
        print("\n1. Testing direct access...")
        response = requests.get(url, headers=headers, timeout=30)
        
        print(f"Status Code: {response.status_code}")
        print(f"Content-Type: {response.headers.get('content-type', 'Unknown')}")
        print(f"Content-Length: {len(response.text):,} characters")
        
        if response.status_code == 200:
            content = response.text
            print(f"First 200 characters: {content[:200]}")
            
            # Parse JSONP - fix for ckCardList format
            if 'ckCardList(' in content and content.endswith(');'):
                json_str = re.search(r'ckCardList\((.*)\);', content, re.DOTALL)
                if json_str:
                    try:
                        data = json.loads(json_str.group(1))
                        record_count = len(data)
                        
                        print(f"\n🎉 SUCCESS!")
                        print(f"Records found: {record_count:,}")
                        
                        # Determine if this is 1.4M or 144K
                        if record_count > 1000000:
                            print(f"📊 This IS the full buylist (~1.4M records)")
                        elif record_count > 100000:
                            print(f"📊 This appears to be a large subset (~100K+ records)")
                        else:
                            print(f"📊 This appears to be a smaller dataset")
                        
                        print(f"\nFirst record: {data[0] if data else 'None'}")
                        
                        # Check field structure
                        if data and isinstance(data[0], dict):
                            fields = list(data[0].keys())
                            print(f"Fields: {fields}")
                        
                        return data
                        
                    except json.JSONDecodeError as e:
                        print(f"❌ JSON parse error: {e}")
                        
            else:
                print(f"❌ Not JSONP format or unexpected structure")
                
        else:
            print(f"❌ HTTP Error: {response.status_code}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")
    
    return None

def test_with_session():
    """Test using session approach like your Flask app"""
    
    print(f"\n{'='*70}")
    print("Testing with session approach (like your Flask app)")
    print("=" * 70)
    
    session = requests.Session()
    
    try:
        # First, visit the main page
        print("1. Visiting main Card Kingdom page...")
        main_response = session.get('https://www.cardkingdom.com/', headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }, timeout=15)
        print(f"Main page status: {main_response.status_code}")
        
        # Then try to get buylist
        print("2. Requesting buylist with session...")
        url = "https://www.cardkingdom.com/json/buylist.jsonp"
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'application/javascript, */*;q=0.01',
            'Referer': 'https://www.cardkingdom.com/',
            'Origin': 'https://www.cardkingdom.com'
        }
        
        response = session.get(url, headers=headers, timeout=30)
        print(f"Buylist status: {response.status_code}")
        print(f"Content length: {len(response.text):,} characters")
        
        if response.status_code == 200:
            content = response.text
            
            # Parse JSONP
            if 'buylist(' in content and content.endswith(');'):
                json_str = re.search(r'buylist\((.*)\);', content, re.DOTALL)
                if json_str:
                    try:
                        data = json.loads(json_str.group(1))
                        record_count = len(data)
                        
                        print(f"\n🎉 SESSION SUCCESS!")
                        print(f"Records found: {record_count:,}")
                        
                        # THE ANSWER to your question!
                        if record_count > 1000000:
                            print(f"✅ CONFIRMED: Card Kingdom buylist has ~1.4M records")
                        else:
                            print(f"✅ CONFIRMED: Card Kingdom buylist has {record_count:,} records")
                            
                        return data
                        
                    except json.JSONDecodeError as e:
                        print(f"❌ JSON parse error: {e}")
        
    except Exception as e:
        print(f"❌ Session test failed: {e}")
    
    return None

if __name__ == "__main__":
    print("CARD KINGDOM BUYLIST RECORD COUNT VERIFICATION")
    print("=" * 70)
    print("Testing the EXACT URL your Flask app uses...")
    
    # Test direct access
    data = test_actual_ck_url()
    
    # If that fails, try session approach
    if not data:
        data = test_with_session()
    
    if data:
        print(f"\n{'='*70}")
        print("FINAL ANSWER:")
        print("=" * 70)
        record_count = len(data)
        if record_count > 1000000:
            print(f"📊 Card Kingdom buylist contains {record_count:,} records (~1.4M)")
        else:
            print(f"📊 Card Kingdom buylist contains {record_count:,} records")
        print("✅ This confirms the actual size of the buylist dataset")
    else:
        print(f"\n{'='*70}")
        print("UNABLE TO VERIFY - API ACCESS BLOCKED")
        print("=" * 70)
        print("❌ Could not access Card Kingdom data to verify record count")
        print("💡 The 1.4M vs 144K question remains unresolved")