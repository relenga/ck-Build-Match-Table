import sqlite3

conn = sqlite3.connect('backend/data/MatchDB.sqlite')
cursor = conn.cursor()

# Get total count and some sample data
cursor.execute('SELECT COUNT(*) FROM SetList')
total_sets = cursor.fetchone()[0]

print(f"Total MTGJSON sets: {total_sets}")

# Get a sample of different types
cursor.execute('SELECT SetCode, SetName, Type FROM SetList WHERE Type IS NOT NULL ORDER BY Type, SetName LIMIT 20')
samples = cursor.fetchall()

print("\nSample sets by type:")
current_type = None
for code, name, set_type in samples:
    if set_type != current_type:
        print(f"\n{set_type}:")
        current_type = set_type
    print(f"  {code}: {name}")

# Get type distribution
cursor.execute('SELECT Type, COUNT(*) FROM SetList GROUP BY Type ORDER BY COUNT(*) DESC')
type_counts = cursor.fetchall()

print(f"\nSet type distribution:")
total_checked = 0
for set_type, count in type_counts:
    print(f"  {set_type or 'NULL'}: {count} sets")
    total_checked += count

print(f"\nTotal: {total_checked} sets")

conn.close()