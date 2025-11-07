# -*- coding: utf-8 -*-
"""
Enhanced database diagnostic to check MatchTable data quality
"""

import sqlite3
import os

def check_database():
    """Check database status and MatchTable data quality"""
    print("Checking database status...")
    print("=" * 50)
    
    db_path = './backend/data/mtgjson_data.db'
    
    if not os.path.exists(db_path):
        print(f"Database not found at: {db_path}")
        # Try alternative path
        db_path = './backend/data/MatchDB.sqlite'
        if not os.path.exists(db_path):
            print(f"Database not found at: {db_path}")
            return
        else:
            print(f"Found database at: {db_path}")
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Check MatchTable
        cursor.execute("SELECT COUNT(*) FROM MatchTable")
        total_count = cursor.fetchone()[0]
        print(f"Total MatchTable records: {total_count:,}")
        
        if total_count == 0:
            print("MatchTable is empty")
            conn.close()
            return
        
        # Check for MTGJSON fields population
        fields_to_check = [
            'TcgplayerProductId', 'ScryfallId', 'MultiverseId', 
            'Uuid', 'SetCode', 'SetName', 'Source'
        ]
        
        print(f"\nMTGJSON Field Population:")
        print("-" * 40)
        
        for field in fields_to_check:
            cursor.execute(f"SELECT COUNT(*) FROM MatchTable WHERE {field} IS NOT NULL AND {field} != ''")
            count = cursor.fetchone()[0]
            percentage = (count / total_count * 100) if total_count > 0 else 0
            status = "OK" if percentage > 50 else "WARN" if percentage > 10 else "FAIL"
            print(f"{status} {field}: {count:,} ({percentage:.1f}%)")
        
        # Check Source distribution
        print(f"\nSource Distribution:")
        print("-" * 25)
        cursor.execute("SELECT Source, COUNT(*) FROM MatchTable GROUP BY Source")
        for row in cursor.fetchall():
            source, count = row
            percentage = (count / total_count * 100) if total_count > 0 else 0
            print(f"  {source}: {count:,} ({percentage:.1f}%)")
        
        # Sample records without TcgplayerProductId
        print(f"\nSample records WITHOUT TcgplayerProductId:")
        print("-" * 45)
        cursor.execute("""
            SELECT CkId, CkName, CkEdition, Source, SetCode, TcgplayerProductId 
            FROM MatchTable 
            WHERE TcgplayerProductId IS NULL OR TcgplayerProductId = ''
            LIMIT 5
        """)
        
        for row in cursor.fetchall():
            ck_id, ck_name, ck_edition, source, set_code, tcg_id = row
            print(f"  * {ck_id}: {ck_name} ({ck_edition})")
            print(f"    Source: {source}, SetCode: {set_code}")
        
        # Sample records WITH TcgplayerProductId
        print(f"\nSample records WITH TcgplayerProductId:")
        print("-" * 43)
        cursor.execute("""
            SELECT CkId, CkName, CkEdition, Source, SetCode, TcgplayerProductId 
            FROM MatchTable 
            WHERE TcgplayerProductId IS NOT NULL AND TcgplayerProductId != ''
            LIMIT 5
        """)
        
        for row in cursor.fetchall():
            ck_id, ck_name, ck_edition, source, set_code, tcg_id = row
            print(f"  * {ck_id}: {ck_name} ({ck_edition})")
            print(f"    Source: {source}, TcgId: {tcg_id}")
        
    except Exception as e:
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        conn.close()

if __name__ == "__main__":
    print("DATABASE DIAGNOSTIC TOOL")
    print("=" * 50)
    check_database()
    print("\nDiagnostic complete!")