import sqlite3

conn = sqlite3.connect('backend/data/MatchDB.sqlite')
cursor = conn.cursor()

cursor.execute('SELECT COUNT(*) FROM EditionAlias')
count = cursor.fetchone()[0]
print(f'EditionAlias actual count: {count}')

if count > 0:
    cursor.execute('SELECT AliasName, SetCode FROM EditionAlias LIMIT 10')
    samples = cursor.fetchall()
    print('Sample records:')
    for alias, code in samples:
        print(f"  '{alias}' -> {code}")
else:
    print("No records found in EditionAlias table")

conn.close()