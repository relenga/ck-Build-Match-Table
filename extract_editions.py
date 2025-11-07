import sqlite3
import json

conn = sqlite3.connect('backend/data/MatchDB.sqlite')
cursor = conn.cursor()

print("=== MTGJSON SET CODES AND NAMES ===")
cursor.execute('SELECT SetCode, SetName FROM SetList ORDER BY SetCode')
mtgjson_sets = cursor.fetchall()

print(f"Total MTGJSON sets: {len(mtgjson_sets)}")
print("\nFirst 20 MTGJSON sets:")
for i, (code, name) in enumerate(mtgjson_sets[:20]):
    print(f"{code:6} | {name}")

print("\n=== CARD KINGDOM EDITION NAMES ===")
# Get unique CK editions from error table (since process is running)
cursor.execute('SELECT DISTINCT Edition FROM MtgJsonApiError ORDER BY Edition')
ck_editions = cursor.fetchall()

print(f"Total Card Kingdom editions: {len(ck_editions)}")
print("\nAll Card Kingdom editions:")
for edition in ck_editions:
    print(f"- '{edition[0]}'")

conn.close()

# Save to files for analysis
with open('mtgjson_sets.txt', 'w') as f:
    f.write("SetCode | SetName\n")
    f.write("-" * 50 + "\n")
    for code, name in mtgjson_sets:
        f.write(f"{code:6} | {name}\n")

with open('ck_editions.txt', 'w') as f:
    f.write("Card Kingdom Editions\n")
    f.write("-" * 25 + "\n")
    for edition in ck_editions:
        f.write(f"{edition[0]}\n")

print(f"\nFiles saved: mtgjson_sets.txt ({len(mtgjson_sets)} sets) and ck_editions.txt ({len(ck_editions)} editions)")