import sqlite3
import re
from difflib import SequenceMatcher

def similarity(a, b):
    """Calculate similarity between two strings"""
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()

def normalize_name(name):
    """Normalize set names for better matching"""
    # Remove common suffixes and prefixes
    name = re.sub(r'\s*\(.*\)$', '', name)  # Remove parenthetical
    name = re.sub(r'^Magic:\s*', '', name)  # Remove "Magic: " prefix
    name = re.sub(r'^Magic\s+', '', name)   # Remove "Magic " prefix
    name = name.strip()
    return name

def build_comprehensive_mappings():
    """Build comprehensive edition mappings from MTGJSON data"""
    
    conn = sqlite3.connect('backend/data/MatchDB.sqlite')
    cursor = conn.cursor()
    
    # Get all MTGJSON sets
    cursor.execute('SELECT SetCode, SetName FROM SetList ORDER BY SetName')
    mtgjson_sets = cursor.fetchall()
    
    print(f"Found {len(mtgjson_sets)} MTGJSON sets")
    
    # Create mappings
    mappings = {}
    
    # Direct name mappings (SetName -> SetCode)
    for set_code, set_name in mtgjson_sets:
        mappings[set_name] = set_code
        
        # Also add normalized versions
        normalized = normalize_name(set_name)
        if normalized != set_name:
            mappings[normalized] = set_code
    
    # Add common Card Kingdom variations
    additional_mappings = {}
    for set_code, set_name in mtgjson_sets:
        # Common variations
        if "Core Set" in set_name:
            # "Core Set 2020" -> "Magic 2020", "M20 Core Set", etc.
            year = re.search(r'(\d{4})', set_name)
            if year:
                year_val = year.group(1)
                additional_mappings[f"Magic {year_val}"] = set_code
                additional_mappings[f"M{year_val[-2:]} Core Set"] = set_code
        
        # Edition variations
        if "Edition" in set_name:
            # "9th Edition" might also be "Ninth Edition"
            number_words = {
                '4th': 'Fourth', '5th': 'Fifth', '6th': 'Sixth', '7th': 'Seventh',
                '8th': 'Eighth', '9th': 'Ninth', '10th': 'Tenth'
            }
            for num, word in number_words.items():
                if num in set_name:
                    alt_name = set_name.replace(num, word)
                    additional_mappings[alt_name] = set_code
                elif word in set_name:
                    alt_name = set_name.replace(word, num)
                    additional_mappings[alt_name] = set_code
        
        # Commander variations
        if set_name.startswith("Commander"):
            # "Commander 2020" -> "Commander Collection"
            year_match = re.search(r'Commander (\d{4})', set_name)
            if year_match:
                year = year_match.group(1)
                additional_mappings[f"Commander Collection {year}"] = set_code
    
    # Add additional mappings
    mappings.update(additional_mappings)
    
    # Clear and populate EditionAlias table
    cursor.execute('DELETE FROM EditionAlias')
    print(f"Cleared existing EditionAlias records")
    
    # Prepare batch insert with required timestamp fields
    from datetime import datetime
    current_time = datetime.utcnow().isoformat() + "Z"
    
    insert_data = [
        (alias_name, set_code, current_time, current_time) 
        for alias_name, set_code in mappings.items()
    ]
    
    try:
        cursor.executemany(
            'INSERT INTO EditionAlias (AliasName, SetCode, CreateDate, UpdateDate) VALUES (?, ?, ?, ?)',
            insert_data
        )
        inserted = cursor.rowcount
        conn.commit()
        print(f"Successfully committed {inserted} mappings to database")
    except sqlite3.Error as e:
        print(f"Error during batch insert: {e}")
        conn.rollback()
        inserted = 0
    
    # Show some examples
    print(f"\nInserted {inserted} mappings into EditionAlias table")
    print("\nSample mappings:")
    cursor.execute('SELECT AliasName, SetCode FROM EditionAlias ORDER BY AliasName LIMIT 20')
    samples = cursor.fetchall()
    for alias, code in samples:
        print(f"  '{alias}' -> {code}")
    
    conn.close()
    return inserted

if __name__ == "__main__":
    build_comprehensive_mappings()