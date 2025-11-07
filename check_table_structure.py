import sqlite3

conn = sqlite3.connect('backend/data/MatchDB.sqlite')
cursor = conn.cursor()

# Get table structure
cursor.execute('PRAGMA table_info(MatchTable)')
columns = cursor.fetchall()

print("MatchTable columns:")
for col in columns:
    print(f"  {col[1]} ({col[2]})")

print(f"\nTotal records: {cursor.execute('SELECT COUNT(*) FROM MatchTable').fetchone()[0]}")

# Get a few sample records with actual column names
cursor.execute('SELECT * FROM MatchTable LIMIT 3')
sample_records = cursor.fetchall()

print("\nSample records (first few fields):")
for i, record in enumerate(sample_records, 1):
    print(f"Record {i}: {record[:10]}...")  # First 10 fields

conn.close()