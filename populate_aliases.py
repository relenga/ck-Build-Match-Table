import sqlite3
from edition_mappings import EDITION_MAPPINGS

def populate_edition_aliases():
    """Populate the EditionAlias table with Card Kingdom to MTGJSON mappings"""
    
    conn = sqlite3.connect('backend/data/MatchDB.sqlite')
    cursor = conn.cursor()
    
    # Clear existing aliases
    cursor.execute('DELETE FROM EditionAlias')
    
    # Insert all mappings
    inserted = 0
    for ck_edition, mtgjson_code in EDITION_MAPPINGS.items():
        try:
            cursor.execute(
                'INSERT INTO EditionAlias (AliasName, SetCode) VALUES (?, ?)',
                (ck_edition, mtgjson_code)
            )
            inserted += 1
        except sqlite3.Error as e:
            print(f"Error inserting {ck_edition} -> {mtgjson_code}: {e}")
    
    conn.commit()
    conn.close()
    
    print(f"Successfully inserted {inserted} edition mappings into EditionAlias table")
    return inserted

if __name__ == "__main__":
    populate_edition_aliases()