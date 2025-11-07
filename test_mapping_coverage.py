# -*- coding: utf-8 -*-
"""Test edition mapping coverage."""

import sqlite3

def test_mapping_coverage():
    conn = sqlite3.connect('./backend/data/MatchDB.sqlite')
    cursor = conn.cursor()
    
    # Get all unique CkEdition values from MatchTable
    cursor.execute("SELECT DISTINCT CkEdition FROM MatchTable WHERE CkEdition IS NOT NULL")
    ck_editions = [row[0] for row in cursor.fetchall()]
    
    print(f"Found {len(ck_editions)} unique Card Kingdom editions in MatchTable")
    print("\n=== Mapping Results ===")
    
    mapped_count = 0
    unmapped = []
    
    for edition in ck_editions:
        # Try direct SetName match
        cursor.execute("SELECT SetCode FROM SetList WHERE SetName = ?", (edition,))
        direct = cursor.fetchone()
        
        if direct:
            print(f"✅ '{edition}' -> {direct[0]} (direct)")
            mapped_count += 1
        else:
            # Try alias match  
            cursor.execute("SELECT SetCode FROM EditionAlias WHERE AliasName = ?", (edition,))
            alias = cursor.fetchone()
            
            if alias:
                print(f"✅ '{edition}' -> {alias[0]} (alias)")
                mapped_count += 1
            else:
                print(f"❌ '{edition}' -> NO MATCH")
                unmapped.append(edition)
    
    print(f"\n=== Summary ===")
    print(f"Total editions: {len(ck_editions)}")
    print(f"Mapped: {mapped_count} ({mapped_count/len(ck_editions)*100:.1f}%)")
    print(f"Unmapped: {len(unmapped)} ({len(unmapped)/len(ck_editions)*100:.1f}%)")
    
    if unmapped:
        print(f"\nUnmapped editions:")
        for edition in unmapped:
            print(f"  - '{edition}'")
    
    conn.close()

if __name__ == "__main__":
    test_mapping_coverage()