#!/usr/bin/env python3
"""
Test script to directly call the Card Kingdom import function
"""

import sys
import os
sys.path.append(os.path.dirname(__file__))

from app import load_cardkingdom_buylist

def test_cardkingdom_import():
    """Test the Card Kingdom import function directly"""
    print("Testing Card Kingdom import...")
    print("=" * 50)
    
    try:
        df = load_cardkingdom_buylist()
        print(f"✅ Success! Imported {len(df)} rows")
        print(f"Columns: {list(df.columns)}")
        
        if not df.empty:
            print("\nSample data:")
            print(df.head().to_string())
            
            if 'price' in df.columns:
                print(f"\nPrice statistics:")
                print(f"Min price: {df['price'].min()}")
                print(f"Max price: {df['price'].max()}")
                print(f"Average price: {df['price'].mean():.2f}")
                
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_cardkingdom_import()