import sqlite3

conn = sqlite3.connect('backend/data/MatchDB.sqlite')
cursor = conn.cursor()

# Get distinct editions that are failing
cursor.execute('SELECT DISTINCT Edition FROM MtgJsonApiError ORDER BY ErrorId DESC LIMIT 10')
editions = cursor.fetchall()

print('Card Kingdom editions that failed to map:')
for edition in editions:
    print(f"- '{edition[0]}'")

conn.close()