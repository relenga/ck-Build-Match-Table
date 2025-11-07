# -*- coding: utf-8 -*-
"""Check edition mapping examples."""

import sqlite3
import os

def check_edition_mapping():
    db_path = './backend/data/MatchDB.sqlite'
    
    if not os.path.exists(db_path):
        print(f"Database not found at: {db_path}")
        return
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print("=== SetList Sample (first 10 sets) ===")
        cursor.execute("SELECT SetCode, SetName, ReleaseDate, Type FROM SetList ORDER BY ReleaseDate DESC LIMIT 10")
        for row in cursor.fetchall():
            print(f"{row[0]:8} | {row[1]:30} | {row[2]:12} | {row[3]}")
        
        print("\n=== EditionAlias Sample (first 10 aliases) ===")
        cursor.execute("SELECT AliasName, SetCode FROM EditionAlias LIMIT 10")
        for row in cursor.fetchall():
            print(f"{row[0]:30} -> {row[1]}")
        
        print("\n=== MatchTable CkEdition Examples ===")
        cursor.execute("SELECT DISTINCT CkEdition FROM MatchTable LIMIT 10")
        editions = [row[0] for row in cursor.fetchall()]
        
        for edition in editions:
            print(f"\nCard Kingdom Edition: '{edition}'")
            
            # Try to map it
            cursor.execute("SELECT SetCode FROM SetList WHERE SetName = ?", (edition,))
            direct_match = cursor.fetchone()
            if direct_match:
                print(f"  -> Direct match: {direct_match[0]}")
            else:
                cursor.execute("SELECT SetCode FROM EditionAlias WHERE AliasName = ?", (edition,))
                alias_match = cursor.fetchone()
                if alias_match:
                    print(f"  -> Alias match: {alias_match[0]}")
                else:
                    print(f"  -> NO MATCH FOUND")
        
        conn.close()
        
    except Exception as e:
        print(f"Error accessing database: {e}")

if __name__ == "__main__":
    check_edition_mapping()