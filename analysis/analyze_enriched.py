import sqlite3

conn = sqlite3.connect('backend/data/MatchDB.sqlite')
cursor = conn.cursor()

print("=== ENRICHED MATCH TABLE ANALYSIS ===")
print(f"Total records: {cursor.execute('SELECT COUNT(*) FROM MatchTable').fetchone()[0]}")

# Sample enriched records
cursor.execute('''
    SELECT 
        CkName, CkEdition, CkPrice, CkRarity,
        Name, SetCode, SetName, CollectorNumber, 
        Rarity, TypeLine, ManaCost, ConvertedManaCost,
        Artist, ScryfallId
    FROM MatchTable 
    LIMIT 8
''')

records = cursor.fetchall()
print("\nSample enriched records:")
print("=" * 90)

for i, record in enumerate(records, 1):
    (ck_name, ck_edition, ck_price, ck_rarity, 
     mtg_name, set_code, set_name, collector_num,
     mtg_rarity, type_line, mana_cost, cmc, artist, scryfall_id) = record
    
    print(f"{i:2}. CARD KINGDOM:")
    print(f"    Name: '{ck_name}' | Edition: {ck_edition} | Price: ${ck_price}")
    print(f"    CK Rarity: {ck_rarity}")
    print(f"   MTGJSON ENRICHMENT:")
    print(f"    Name: '{mtg_name}' | Set: {set_code} ({set_name})")
    print(f"    Collector #: {collector_num} | Rarity: {mtg_rarity}")
    print(f"    Type: {type_line}")
    print(f"    Mana Cost: {mana_cost or 'N/A'} | CMC: {cmc}")
    print(f"    Artist: {artist} | Scryfall ID: {scryfall_id[:8] if scryfall_id else 'N/A'}...")
    print("-" * 90)

# Statistics
cursor.execute('SELECT DISTINCT SetCode, SetName FROM MatchTable')
sets = cursor.fetchall()
print(f"\nSets processed: {len(sets)}")
for set_code, set_name in sets:
    cursor.execute('SELECT COUNT(*) FROM MatchTable WHERE SetCode = ?', (set_code,))
    count = cursor.fetchone()[0]
    print(f"  {set_code}: {set_name} ({count} cards)")

# Price analysis
cursor.execute('SELECT MIN(CkPrice), MAX(CkPrice), AVG(CkPrice) FROM MatchTable WHERE CkPrice > 0')
price_stats = cursor.fetchone()
if price_stats[0] is not None:
    print(f"\nPrice range: ${price_stats[0]:.2f} - ${price_stats[1]:.2f} (avg: ${price_stats[2]:.2f})")

# Rarity distribution
cursor.execute('SELECT Rarity, COUNT(*) FROM MatchTable GROUP BY Rarity ORDER BY COUNT(*) DESC')
rarities = cursor.fetchall()
print(f"\nRarity distribution:")
for rarity, count in rarities:
    print(f"  {rarity}: {count} cards")

conn.close()