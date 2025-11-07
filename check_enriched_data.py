import sqlite3
import json

conn = sqlite3.connect('backend/data/MatchDB.sqlite')
cursor = conn.cursor()

print("=== ENRICHED MATCH TABLE DATA ===")
print(f"Total records: {cursor.execute('SELECT COUNT(*) FROM MatchTable').fetchone()[0]}")

# Get sample records with key fields
cursor.execute('''
    SELECT 
        CkName, CkEdition, CkPrice, 
        SetCode, Name, ManaCost, Type, Rarity,
        ConvertedManaCost, Colors, ColorIdentity
    FROM MatchTable 
    LIMIT 10
''')

records = cursor.fetchall()
print("\nSample enriched records:")
print("-" * 80)

for i, record in enumerate(records, 1):
    (ck_name, ck_edition, ck_price, set_code, mtg_name, mana_cost, 
     card_type, rarity, cmc, colors, color_identity) = record
    
    print(f"{i:2}. Card Kingdom: '{ck_name}' [{ck_edition}] ${ck_price}")
    print(f"    MTGJSON: '{mtg_name}' [{set_code}] {mana_cost or 'N/A'}")
    print(f"    Type: {card_type} | Rarity: {rarity} | CMC: {cmc}")
    if colors:
        print(f"    Colors: {colors}")
    print()

# Check unique sets processed
cursor.execute('SELECT DISTINCT SetCode FROM MatchTable')
sets = cursor.fetchall()
print(f"Sets involved in this batch: {[s[0] for s in sets]}")

# Check price range
cursor.execute('SELECT MIN(CkPrice), MAX(CkPrice), AVG(CkPrice) FROM MatchTable WHERE CkPrice IS NOT NULL')
price_stats = cursor.fetchone()
if price_stats[0] is not None:
    print(f"Price range: ${price_stats[0]:.2f} - ${price_stats[1]:.2f} (avg: ${price_stats[2]:.2f})")

conn.close()