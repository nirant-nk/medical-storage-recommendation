import sqlite3
import os

def show_sqlite_commands():
    print("=" * 60)
    print("SQLITE DATABASE VIEWING COMMANDS (Similar to MySQL)")
    print("=" * 60)
    
    # Connect to database
    conn = sqlite3.connect('dev.db')
    cursor = conn.cursor()
    
    print("\n1. SHOW DATABASES (SQLite equivalent)")
    print("   In SQLite, you work with one database file at a time")
    print(f"   Current database: dev.db")
    print(f"   Database size: {os.path.getsize('dev.db')} bytes")
    
    print("\n2. SHOW TABLES (SQLite equivalent)")
    print("   Command: .tables")
    print("   Python equivalent:")
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    for table in tables:
        print(f"   - {table[0]}")
    
    print("\n3. DESCRIBE TABLE (SQLite equivalent)")
    print("   Command: .schema table_name")
    print("   Python equivalent:")
    for table in tables:
        table_name = table[0]
        print(f"\n   Table: {table_name}")
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = cursor.fetchall()
        print("   Columns:")
        for col in columns:
            print(f"     {col[1]} ({col[2]}) {'NOT NULL' if col[3] else 'NULL'} {'PRIMARY KEY' if col[5] else ''}")
    
    print("\n4. SELECT * FROM table_name LIMIT 5")
    print("   Python equivalent:")
    for table in tables:
        table_name = table[0]
        if table_name != 'sqlite_sequence':  # Skip system table
            print(f"\n   Table: {table_name}")
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            count = cursor.fetchone()[0]
            print(f"   Total rows: {count}")
            
            if count > 0:
                cursor.execute(f"SELECT * FROM {table_name} LIMIT 3")
                rows = cursor.fetchall()
                cursor.execute(f"PRAGMA table_info({table_name})")
                columns = cursor.fetchall()
                col_names = [col[1] for col in columns]
                
                print("   Sample data:")
                for row in rows:
                    print(f"     {dict(zip(col_names, row))}")
    
    print("\n5. SHOW INDEXES")
    print("   Command: .indices table_name")
    print("   Python equivalent:")
    for table in tables:
        table_name = table[0]
        if table_name != 'sqlite_sequence':
            cursor.execute(f"PRAGMA index_list({table_name})")
            indexes = cursor.fetchall()
            if indexes:
                print(f"   Table {table_name} indexes:")
                for idx in indexes:
                    print(f"     - {idx[1]} ({'UNIQUE' if idx[2] else 'NON-UNIQUE'})")
    
    print("\n6. SHOW FOREIGN KEYS")
    print("   Command: .foreignkeys")
    print("   Python equivalent:")
    for table in tables:
        table_name = table[0]
        if table_name != 'sqlite_sequence':
            cursor.execute(f"PRAGMA foreign_key_list({table_name})")
            fks = cursor.fetchall()
            if fks:
                print(f"   Table {table_name} foreign keys:")
                for fk in fks:
                    print(f"     {fk[3]} -> {fk[2]}.{fk[4]}")
    
    conn.close()
    
    print("\n" + "=" * 60)
    print("SQLITE COMMAND LINE EQUIVALENTS")
    print("=" * 60)
    print("""
To use SQLite command line interface:

1. Open terminal and navigate to database directory
2. Run: sqlite3 dev.db
3. Use these commands:

   .help                    - Show all available commands
   .tables                  - List all tables
   .schema                  - Show schema for all tables
   .schema table_name       - Show schema for specific table
   .headers on              - Show column headers in SELECT results
   .mode column             - Format output in columns
   .width 10 20 30          - Set column widths
   .quit                    - Exit SQLite

   SELECT * FROM Users;     - Query data
   SELECT COUNT(*) FROM Medicine;  - Count records
   .indices table_name      - Show indexes
   .foreignkeys             - Show foreign key constraints

Example session:
   sqlite3 dev.db
   .headers on
   .mode column
   .tables
   SELECT * FROM Users LIMIT 5;
   .quit
""")

if __name__ == "__main__":
    show_sqlite_commands()

