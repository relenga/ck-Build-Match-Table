#!/usr/bin/env python3
"""
Quick analysis to check for duplicate part numbers in Card Kingdom buylist
"""

import requests
import json
import pandas as pd
from collections import Counter

def fetch_card_kingdom_buylist():
    """Fetch the Card Kingdom buylist data"""
    print("Fetching Card Kingdom buylist...")
    
    # Card Kingdom JSONP endpoint
    url = "https://www.cardkingdom.com/admin/buylist/stock_searches/commander_stock?callback=jQuery"
    
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        
        # Remove JSONP wrapper
        json_str = response.text
        if json_str.startswith('jQuery('):
            json_str = json_str[7:-2]  # Remove 'jQuery(' and ');'
        
        data = json.loads(json_str)
        return data
        
    except Exception as e:
        print(f"Error fetching data: {e}")
        return None

def analyze_duplicates(data):
    """Analyze the data for duplicates"""
    
    if not data:
        print("No data to analyze")
        return
    
    records = data
    total_records = len(records)
    print(f"\nTotal records in buylist: {total_records:,}")
    
    # Convert to DataFrame for easier analysis
    df = pd.DataFrame(records)
    
    print(f"Columns available: {list(df.columns)}")
    
    # Check for duplicate IDs (part numbers)
    if 'id' in df.columns:
        unique_ids = df['id'].nunique()
        duplicate_ids = total_records - unique_ids
        
        print(f"\nID Analysis:")
        print(f"  Unique IDs: {unique_ids:,}")
        print(f"  Total records: {total_records:,}")
        print(f"  Duplicate IDs: {duplicate_ids:,}")
        print(f"  Duplication rate: {(duplicate_ids/total_records)*100:.1f}%")
        
        if duplicate_ids > 0:
            # Show some examples of duplicates
            id_counts = df['id'].value_counts()
            duplicated_ids = id_counts[id_counts > 1].head(10)
            
            print(f"\nTop 10 most duplicated IDs:")
            for id_val, count in duplicated_ids.items():
                examples = df[df['id'] == id_val][['name', 'edition', 'foil', 'price']].head(3)
                print(f"  ID {id_val} appears {count} times:")
                for _, row in examples.iterrows():
                    foil_status = "foil" if row.get('foil') else "regular"
                    print(f"    - {row.get('name', 'N/A')} ({row.get('edition', 'N/A')}) - {foil_status} - ${row.get('price', 'N/A')}")
                print()
    else:
        print("No 'id' column found in data")
    
    # Check for duplicate card names + editions
    if 'name' in df.columns and 'edition' in df.columns:
        df['name_edition'] = df['name'].astype(str) + " | " + df['edition'].astype(str)
        unique_name_editions = df['name_edition'].nunique()
        
        print(f"\nName + Edition Analysis:")
        print(f"  Unique name+edition combinations: {unique_name_editions:,}")
        print(f"  Average records per unique card: {total_records/unique_name_editions:.1f}")
        
        # Show some examples of same name+edition with multiple records
        name_edition_counts = df['name_edition'].value_counts()
        multi_records = name_edition_counts[name_edition_counts > 1].head(5)
        
        if len(multi_records) > 0:
            print(f"\nTop 5 name+edition combinations with multiple records:")
            for name_edition, count in multi_records.items():
                examples = df[df['name_edition'] == name_edition][['id', 'foil', 'price', 'quantity']].head(3)
                print(f"  '{name_edition}' has {count} records:")
                for _, row in examples.iterrows():
                    foil_status = "foil" if row.get('foil') else "regular"
                    print(f"    ID: {row.get('id')}, {foil_status}, ${row.get('price')}, qty: {row.get('quantity')}")
                print()

if __name__ == "__main__":
    print("Card Kingdom Buylist Duplicate Analysis")
    print("=" * 50)
    
    # Fetch data
    buylist_data = fetch_card_kingdom_buylist()
    
    if buylist_data:
        analyze_duplicates(buylist_data)
    else:
        print("Failed to fetch buylist data")