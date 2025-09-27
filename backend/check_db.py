import sqlite3

# Connect to the database
conn = sqlite3.connect('dev.db')
cursor = conn.cursor()

# Get all table names
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()

print('Existing tables:')
for table in tables:
    print(f'- {table[0]}')

# Check data in existing tables
print('\nData counts:')
for table in tables:
    table_name = table[0]
    try:
        cursor.execute(f'SELECT COUNT(*) FROM {table_name}')
        count = cursor.fetchone()[0]
        print(f'{table_name}: {count} records')
    except Exception as e:
        print(f'{table_name}: Error - {e}')

conn.close()
