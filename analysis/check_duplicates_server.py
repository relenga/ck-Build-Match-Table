#!/usr/bin/env python3
"""
Quick analysis to check for duplicate part numbers in Card Kingdom buylist
Uses localhost Flask server to get data
"""

import requests
import json
import pandas as pd
from collections import Counter

def get_buylist_from_server():
    """Get buylist data from local Flask server"""
    print("Fetching Card Kingdom buylist via local server...")
    
    try:
        # First try to import via server
        import_url = "http://localhost:5000/api/import-cardkingdom"
        response = requests.post(import_url, timeout=60)
        
        if response.status_code == 200:
            print("Successfully imported data to server")
            
            # Now get the data
            get_url = "http://localhost:5000/api/buylist-data"
            response = requests.get(get_url, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                return data.get('data', [])
            else:
                print(f"Error getting data: {response.status_code}")
                return None
        else:
            print(f"Error importing data: {response.status_code} - {response.text}")
            return None
            
    except requests.exceptions.ConnectionError:
        print("Could not connect to Flask server. Please start the server with: cd backend && python app.py")
        return None
    except Exception as e:
        print(f"Error: {e}")
        return None

def analyze_duplicates(records):
    """Analyze the data for duplicates"""
    
    if not records:
        print("No data to analyze")
        return
    
    total_records = len(records)
    print(f"\nTotal records in buylist: {total_records:,}")
    
    # Convert to DataFrame for easier analysis
    df = pd.DataFrame(records)
    
    print(f"Columns available: {list(df.columns)}")
    
    # Check for duplicate IDs (part numbers)
    if 'id' in df.columns:
        unique_ids = df['id'].nunique()
        duplicate_ids = total_records - unique_ids
        
        print(f"\n{'='*50}")
        print(f"ID DUPLICATE ANALYSIS")
        print(f"{'='*50}")
        print(f"  Unique IDs: {unique_ids:,}")
        print(f"  Total records: {total_records:,}")
        print(f"  Duplicate IDs: {duplicate_ids:,}")
        print(f"  Duplication rate: {(duplicate_ids/total_records)*100:.1f}%")
        
        if duplicate_ids > 0:
            print(f"\n❌ DUPLICATE IDs FOUND!")
            # Show some examples of duplicates
            id_counts = df['id'].value_counts()
            duplicated_ids = id_counts[id_counts > 1].head(5)
            
            print(f"\nTop 5 most duplicated IDs:")
            for id_val, count in duplicated_ids.items():
                examples = df[df['id'] == id_val][['name', 'edition', 'foil', 'price']].head(3)
                print(f"  ID {id_val} appears {count} times:")
                for _, row in examples.iterrows():
                    foil_status = "foil" if row.get('foil') else "regular"
                    print(f"    - {row.get('name', 'N/A')} ({row.get('edition', 'N/A')}) - {foil_status} - ${row.get('price', 'N/A')}")
                print()
        else:
            print(f"\n✅ NO DUPLICATE IDs - Each record has a unique Card Kingdom ID")
    else:
        print("No 'id' column found in data")
    
    # Check for duplicate card names + editions (but different IDs)
    if 'name' in df.columns and 'edition' in df.columns:
        df['name_edition'] = df['name'].astype(str) + " | " + df['edition'].astype(str)
        unique_name_editions = df['name_edition'].nunique()
        
        print(f"\n{'='*50}")
        print(f"CARD VARIANT ANALYSIS")
        print(f"{'='*50}")
        print(f"  Unique name+edition combinations: {unique_name_editions:,}")
        print(f"  Total records: {total_records:,}")
        print(f"  Average records per unique card: {total_records/unique_name_editions:.1f}")
        
        # Show some examples of same name+edition with multiple records (different conditions/foil)
        name_edition_counts = df['name_edition'].value_counts()
        multi_records = name_edition_counts[name_edition_counts > 1].head(5)
        
        if len(multi_records) > 0:
            print(f"\nSame card with multiple variants (different IDs):")
            for name_edition, count in multi_records.items():
                examples = df[df['name_edition'] == name_edition][['id', 'foil', 'price', 'quantity']].head(3)
                print(f"  '{name_edition}' has {count} different listings:")
                for _, row in examples.iterrows():
                    foil_status = "foil" if row.get('foil') else "regular"
                    print(f"    ID: {row.get('id')}, {foil_status}, ${row.get('price')}, qty: {row.get('quantity')}")
                print()
                
        # Calculate what percentage are truly unique cards vs variants
        variant_records = total_records - unique_name_editions
        print(f"\n📊 SUMMARY:")
        print(f"  Unique cards (name+edition): {unique_name_editions:,}")
        print(f"  Variant records (foil/condition): {variant_records:,}")
        print(f"  Variant percentage: {(variant_records/total_records)*100:.1f}%")

if __name__ == "__main__":
    print("Card Kingdom Buylist Duplicate Analysis")
    print("=" * 50)
    
    # Get data from server
    buylist_records = get_buylist_from_server()
    
    if buylist_records:
        analyze_duplicates(buylist_records)
    else:
        print("\nFailed to get buylist data")
        print("Make sure your Flask server is running: cd backend && python app.py")