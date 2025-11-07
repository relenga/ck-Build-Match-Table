#!/usr/bin/env python3
"""
Debug script to test the matching process and see what's happening with MTGJSON data
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from db_utils import get_db_connection
import pandas as pd
from collector_number_helpers import (
    fetch_mtgjson_set, extract_scalar_fields, match_ck_card_to_mtgjson,
    process_allidentifiers_data, map_edition_to_setcode
)

def debug_step6_matching():
    """Debug the Step 6 set-level matching process"""
    print("🔍 DEBUGGING STEP 6 MATCHING PROCESS")
    print("=" * 50)
    
    # Get some sample data from buylist
    with get_db_connection() as conn:
        # Get a small sample of buylist data
        sample_query = """
        SELECT CkId, CkName, CkEdition, CkRarity, CkPrice, CkQuantity, CkFoil
        FROM buylist_data 
        WHERE CkEdition IS NOT NULL 
        LIMIT 5
        """
        
        try:
            df = pd.read_sql_query(sample_query, conn)
            if df.empty:
                print("❌ No buylist data found! Please run Step 1 first.")
                return
                
            print(f"📊 Found {len(df)} sample records:")
            for _, row in df.iterrows():
                print(f"  • {row['CkId']}: {row['CkName']} ({row['CkEdition']})")
            
            print("\n🎯 TESTING EDITION MAPPING:")
            print("-" * 30)
            
            # Test edition mapping for each record
            for _, row in df.iterrows():
                edition = str(row['CkEdition'])
                set_code = map_edition_to_setcode(edition)
                print(f"Edition '{edition}' → SetCode '{set_code}'")
                
                if not set_code:
                    print(f"  ❌ No mapping found for edition '{edition}'")
                    continue
                
                print(f"\n🌍 TESTING MTGJSON SET FETCH:")
                print("-" * 30)
                
                # Test fetching MTGJSON set
                mtgjson_set = fetch_mtgjson_set(set_code)
                if not mtgjson_set:
                    print(f"  ❌ Failed to fetch MTGJSON set '{set_code}'")
                    continue
                
                cards = mtgjson_set.get('cards', [])
                print(f"  ✅ Fetched set '{set_code}' with {len(cards)} cards")
                
                if len(cards) > 0:
                    sample_card = cards[0]
                    print(f"  📋 Sample card fields: {list(sample_card.keys())[:10]}...")
                
                print(f"\n🎯 TESTING CARD MATCHING:")
                print("-" * 30)
                
                # Test matching this CK card to MTGJSON cards
                ck_card_dict = row.to_dict()
                matched_card = match_ck_card_to_mtgjson(ck_card_dict, cards)
                
                if not matched_card:
                    print(f"  ❌ No match found for '{row['CkName']}' in set '{set_code}'")
                    
                    # Show some cards from the set for comparison
                    print(f"  📋 First 3 cards in set '{set_code}':")
                    for i, card in enumerate(cards[:3]):
                        print(f"    {i+1}. {card.get('name', 'N/A')} (#{card.get('number', 'N/A')})")
                    continue
                
                print(f"  ✅ MATCH FOUND!")
                print(f"    CK Card: {row['CkName']}")
                print(f"    MTGJSON Card: {matched_card.get('name', 'N/A')}")
                print(f"    Collector Number: {matched_card.get('number', 'N/A')}")
                
                print(f"\n📊 TESTING FIELD EXTRACTION:")
                print("-" * 30)
                
                # Test field extraction
                mtgjson_fields = extract_scalar_fields(matched_card)
                print(f"  📋 Extracted fields:")
                for key, value in mtgjson_fields.items():
                    if value is not None:
                        value_str = str(value)[:50] + "..." if len(str(value)) > 50 else str(value)
                        print(f"    {key}: {value_str}")
                
                # Only test first record for now
                break
                
        except Exception as e:
            print(f"❌ Error during debug: {str(e)}")
            import traceback
            traceback.print_exc()

def debug_allidentifiers():
    """Debug the AllIdentifiers matching process"""
    print("\n🔍 DEBUGGING ALLIDENTIFIERS MATCHING")
    print("=" * 50)
    
    try:
        # Check if AllIdentifiers data is loaded
        all_identifiers_data = process_allidentifiers_data()
        if all_identifiers_data is None or all_identifiers_data.empty:
            print("❌ AllIdentifiers data not loaded! Please run Step 3 first.")
            return
        
        print(f"✅ AllIdentifiers loaded: {len(all_identifiers_data)} records")
        print(f"📋 Sample fields: {list(all_identifiers_data.columns)[:10]}...")
        
        # Show sample records with IDs
        sample_with_ids = all_identifiers_data[
            all_identifiers_data['tcgplayerProductId'].notna()
        ].head(3)
        
        if not sample_with_ids.empty:
            print(f"\n📊 Sample records with TcgplayerProductId:")
            for _, row in sample_with_ids.iterrows():
                print(f"  • {row.get('name', 'N/A')} - TcgplayerId: {row.get('tcgplayerProductId', 'N/A')}")
        else:
            print("❌ No records found with TcgplayerProductId")
        
    except Exception as e:
        print(f"❌ Error during AllIdentifiers debug: {str(e)}")
        import traceback
        traceback.print_exc()

def check_matchtable():
    """Check current MatchTable status"""
    print("\n🔍 CHECKING CURRENT MATCHTABLE STATUS")
    print("=" * 50)
    
    with get_db_connection() as conn:
        # Count total records
        total_count = conn.execute("SELECT COUNT(*) FROM MatchTable").fetchone()[0]
        print(f"📊 Total MatchTable records: {total_count}")
        
        if total_count == 0:
            print("ℹ️  MatchTable is empty - no matches to analyze")
            return
        
        # Count records with TcgplayerProductId
        tcg_count = conn.execute(
            "SELECT COUNT(*) FROM MatchTable WHERE TcgplayerProductId IS NOT NULL"
        ).fetchone()[0]
        print(f"🎯 Records with TcgplayerProductId: {tcg_count}")
        
        # Count records with other MTGJSON fields
        fields_to_check = ['ScryfallId', 'MultiverseId', 'Uuid', 'SetCode']
        for field in fields_to_check:
            count = conn.execute(
                f"SELECT COUNT(*) FROM MatchTable WHERE {field} IS NOT NULL"
            ).fetchone()[0]
            print(f"📋 Records with {field}: {count}")
        
        # Sample records without TcgplayerProductId
        sample_query = """
        SELECT CkId, CkName, CkEdition, TcgplayerProductId, ScryfallId, SetCode, Source
        FROM MatchTable 
        WHERE TcgplayerProductId IS NULL 
        LIMIT 5
        """
        
        sample_df = pd.read_sql_query(sample_query, conn)
        if not sample_df.empty:
            print(f"\n📋 Sample records WITHOUT TcgplayerProductId:")
            for _, row in sample_df.iterrows():
                print(f"  • {row['CkId']}: {row['CkName']} ({row['CkEdition']}) - Source: {row['Source']}")

if __name__ == "__main__":
    print("🚀 MTGJSON MATCHING DEBUG TOOL")
    print("=" * 50)
    
    check_matchtable()
    debug_allidentifiers()
    debug_step6_matching()
    
    print("\n✅ Debug analysis complete!")