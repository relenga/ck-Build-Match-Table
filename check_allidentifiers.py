#!/usr/bin/env python3
"""
Quick script to check the AllIdentifiers.json structure
"""

import requests
import json

try:
    print("Downloading AllIdentifiers.json (checking headers first)...")
    
    # First, just get headers to check content type and encoding
    head_response = requests.head("https://mtgjson.com/api/v5/AllIdentifiers.json")
    print(f"Status: {head_response.status_code}")
    print(f"Content-Type: {head_response.headers.get('content-type', 'unknown')}")
    print(f"Content-Encoding: {head_response.headers.get('content-encoding', 'none')}")
    print(f"Content-Length: {head_response.headers.get('content-length', 'unknown')}")
    
    # Now try to get a small portion
    headers = {'Range': 'bytes=0-4999'}  # Get first 5KB
    response = requests.get("https://mtgjson.com/api/v5/AllIdentifiers.json", headers=headers)
    
    print(f"\nResponse status: {response.status_code}")
    print(f"Response headers: {dict(response.headers)}")
    
    # Check if it's compressed
    if response.headers.get('content-encoding') == 'gzip':
        import gzip
        content = gzip.decompress(response.content)
    else:
        content = response.content
    
    # Convert to string
    try:
        content_str = content.decode('utf-8')
        print(f"\nFirst {len(content_str)} characters:")
        print("=" * 50)
        print(content_str[:1000])  # Just first 1000 chars
        print("=" * 50)
    except UnicodeDecodeError as e:
        print(f"Unicode decode error: {e}")
        print(f"Raw bytes (first 100): {content[:100]}")
        # Try different encoding
        try:
            content_str = content.decode('latin1')
            print(f"Decoded with latin1: {content_str[:500]}")
        except:
            print("Failed to decode with latin1 too")
        
        # Try to find the structure pattern
        if content_str.startswith('{"data":'):
            print("\n✓ Structure appears to be: {'data': [...]} format")
        elif content_str.startswith('['):
            print("\n✓ Structure appears to be: direct array format")
        elif content_str.startswith('{'):
            print("\n✓ Structure appears to be: direct object format")
        else:
            print(f"\n? Unknown structure, starts with: {content_str[:20]}")

except Exception as e:
    print(f"Error: {e}")