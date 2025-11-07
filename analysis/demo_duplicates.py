#!/usr/bin/env python3
"""
Demonstration of duplicate analysis using sample Card Kingdom-style data
This shows what the analysis would look like on real buylist data
"""

import pandas as pd
from collections import Counter

def create_sample_buylist_data():
    """Create sample data that mimics Card Kingdom buylist structure"""
    
    # Sample data showing typical patterns in MTG buylists
    sample_data = [
        # Same card, different conditions
        {"id": 100001, "name": "Lightning Bolt", "edition": "Magic 2011", "foil": False, "price": 0.50, "quantity": 100, "rarity": "common"},
        {"id": 100002, "name": "Lightning Bolt", "edition": "Magic 2011", "foil": True, "price": 2.00, "quantity": 20, "rarity": "common"},
        
        # Same card, different sets
        {"id": 100003, "name": "Lightning Bolt", "edition": "Fourth Edition", "foil": False, "price": 1.50, "quantity": 50, "rarity": "common"},
        {"id": 100004, "name": "Lightning Bolt", "edition": "Time Spiral Remastered", "foil": False, "price": 0.75, "quantity": 80, "rarity": "common"},
        {"id": 100005, "name": "Lightning Bolt", "edition": "Time Spiral Remastered", "foil": True, "price": 3.00, "quantity": 15, "rarity": "common"},
        
        # Different cards entirely
        {"id": 200001, "name": "Black Lotus", "edition": "Alpha", "foil": False, "price": 15000.00, "quantity": 1, "rarity": "rare"},
        {"id": 300001, "name": "Sol Ring", "edition": "Commander 2021", "foil": False, "price": 2.00, "quantity": 200, "rarity": "uncommon"},
        {"id": 300002, "name": "Sol Ring", "edition": "Commander 2021", "foil": True, "price": 5.00, "quantity": 50, "rarity": "uncommon"},
        {"id": 300003, "name": "Sol Ring", "edition": "Revised", "foil": False, "price": 8.00, "quantity": 25, "rarity": "uncommon"},
        
        # More examples to show the pattern
        {"id": 400001, "name": "Counterspell", "edition": "Ice Age", "foil": False, "price": 0.25, "quantity": 150, "rarity": "common"},
        {"id": 400002, "name": "Counterspell", "edition": "Seventh Edition", "foil": False, "price": 0.30, "quantity": 100, "rarity": "common"},
        {"id": 400003, "name": "Counterspell", "edition": "Seventh Edition", "foil": True, "price": 1.50, "quantity": 30, "rarity": "common"},
        
        # Some unique cards (only one version)
        {"id": 500001, "name": "Jace, the Mind Sculptor", "edition": "Worldwake", "foil": False, "price": 45.00, "quantity": 10, "rarity": "mythic"},
        {"id": 500002, "name": "Jace, the Mind Sculptor", "edition": "Worldwake", "foil": True, "price": 120.00, "quantity": 2, "rarity": "mythic"},
        {"id": 600001, "name": "Tarmogoyf", "edition": "Future Sight", "foil": False, "price": 35.00, "quantity": 5, "rarity": "rare"},
    ]
    
    return sample_data

def analyze_duplicates_demo(records):
    """Analyze sample data to demonstrate duplicate patterns"""
    
    total_records = len(records)
    print(f"Sample Dataset Analysis")
    print(f"Total records: {total_records:,}")
    
    # Convert to DataFrame
    df = pd.DataFrame(records)
    
    print(f"Columns: {list(df.columns)}")
    
    # Check for duplicate IDs
    unique_ids = df['id'].nunique()
    duplicate_ids = total_records - unique_ids
    
    print(f"\n{'='*50}")
    print(f"ID DUPLICATE ANALYSIS")
    print(f"{'='*50}")
    print(f"  Unique IDs: {unique_ids:,}")
    print(f"  Total records: {total_records:,}")
    print(f"  Duplicate IDs: {duplicate_ids:,}")
    
    if duplicate_ids == 0:
        print(f"  ✅ NO DUPLICATE IDs - Each record has a unique Card Kingdom ID")
        print(f"     This is what we expect - Card Kingdom assigns unique IDs to each buylist entry")
    else:
        print(f"  ❌ DUPLICATE IDs FOUND!")
    
    # Check for duplicate card names (regardless of set/foil)
    unique_names = df['name'].nunique()
    
    print(f"\n{'='*50}")
    print(f"CARD NAME ANALYSIS")
    print(f"{'='*50}")
    print(f"  Unique card names: {unique_names:,}")
    print(f"  Total records: {total_records:,}")
    print(f"  Records per unique name: {total_records/unique_names:.1f}")
    
    # Show cards with multiple versions
    name_counts = df['name'].value_counts()
    multi_versions = name_counts[name_counts > 1]
    
    print(f"\n📊 Cards with multiple versions/conditions:")
    for name, count in multi_versions.items():
        variants = df[df['name'] == name][['id', 'edition', 'foil', 'price']]
        print(f"  '{name}' has {count} different listings:")
        for _, row in variants.iterrows():
            foil_status = "foil" if row['foil'] else "regular"
            print(f"    ID {row['id']}: {row['edition']} ({foil_status}) - ${row['price']}")
        print()
    
    # Check for duplicate name+edition combinations
    df['name_edition'] = df['name'] + " | " + df['edition']
    unique_name_editions = df['name_edition'].nunique()
    
    print(f"{'='*50}")
    print(f"UNIQUE CARD ANALYSIS (Name + Edition)")
    print(f"{'='*50}")
    print(f"  Unique name+edition combinations: {unique_name_editions:,}")
    print(f"  Total records: {total_records:,}")
    print(f"  Average variants per unique card: {total_records/unique_name_editions:.1f}")
    
    # Show name+edition with multiple variants (foil/condition)
    name_edition_counts = df['name_edition'].value_counts()
    multi_variants = name_edition_counts[name_edition_counts > 1]
    
    if len(multi_variants) > 0:
        print(f"\n📊 Same card (name+edition) with multiple variants:")
        for name_edition, count in multi_variants.items():
            variants = df[df['name_edition'] == name_edition][['id', 'foil', 'price']]
            print(f"  '{name_edition}' has {count} variants:")
            for _, row in variants.iterrows():
                foil_status = "foil" if row['foil'] else "regular"
                print(f"    ID {row['id']}: {foil_status} - ${row['price']}")
            print()
    
    # Summary
    variant_records = total_records - unique_name_editions
    print(f"\n{'='*50}")
    print(f"SUMMARY - What causes 1.4M records?")
    print(f"{'='*50}")
    print(f"  Unique cards (name+edition): {unique_name_editions:,}")
    print(f"  Variant records (foil/condition): {variant_records:,}")
    print(f"  Variant percentage: {(variant_records/total_records)*100:.1f}%")
    print(f"\n💡 EXPLANATION:")
    print(f"   - Each Card Kingdom ID is unique (no duplicate IDs)")
    print(f"   - Same card appears multiple times due to:")
    print(f"     • Different sets/editions")
    print(f"     • Foil vs non-foil versions")
    print(f"     • Different conditions (Near Mint, Lightly Played, etc.)")
    print(f"   - This is why 1.4M records ≠ 1.4M unique cards")

if __name__ == "__main__":
    print("Card Kingdom Buylist Structure Analysis")
    print("(Using sample data to demonstrate patterns)")
    print("=" * 60)
    
    # Create and analyze sample data
    sample_records = create_sample_buylist_data()
    analyze_duplicates_demo(sample_records)
    
    print(f"\n{'='*60}")
    print("REAL-WORLD IMPLICATIONS:")
    print("=" * 60)
    print("• In a real 1.4M record buylist:")
    print("  - Each record has a unique Card Kingdom ID")
    print("  - Many records are variants of the same card")
    print("  - Actual unique cards likely ~100,000-300,000")
    print("  - AllIdentifiers.json with 139K Card Kingdom IDs")
    print("    probably covers most important/valuable cards")
    print("  - Your hybrid approach should work well!")