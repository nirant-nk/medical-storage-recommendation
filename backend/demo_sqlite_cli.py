import subprocess
import os

def run_sqlite_commands():
    """Demonstrate SQLite CLI commands"""
    
    print("=" * 70)
    print("SQLITE COMMAND LINE INTERFACE DEMONSTRATION")
    print("=" * 70)
    
    # Commands to run in SQLite CLI
    commands = [
        ".tables",
        ".schema Users",
        ".headers on",
        ".mode column",
        "SELECT * FROM Users LIMIT 3;",
        "SELECT COUNT(*) as Total_Users FROM Users;",
        "SELECT * FROM Medicine LIMIT 3;",
        "SELECT COUNT(*) as Total_Medicines FROM Medicine;",
        ".quit"
    ]
    
    # Create a temporary SQL file
    with open('temp_commands.sql', 'w') as f:
        for cmd in commands:
            f.write(cmd + '\n')
    
    print("Running SQLite CLI commands...")
    print("Commands to execute:")
    for i, cmd in enumerate(commands, 1):
        print(f"{i:2}. {cmd}")
    
    print("\n" + "=" * 70)
    print("SQLITE CLI OUTPUT:")
    print("=" * 70)
    
    try:
        # Run SQLite with the commands
        result = subprocess.run(
            ['sqlite3', 'dev.db', '.read temp_commands.sql'],
            capture_output=True,
            text=True,
            cwd=os.getcwd()
        )
        
        if result.returncode == 0:
            print(result.stdout)
        else:
            print("Error running SQLite commands:")
            print(result.stderr)
            
    except FileNotFoundError:
        print("SQLite3 command not found. Please install SQLite3 or use Python interface.")
        print("\nAlternative: Use Python sqlite3 module (already demonstrated above)")
    
    finally:
        # Clean up
        if os.path.exists('temp_commands.sql'):
            os.remove('temp_commands.sql')
    
    print("\n" + "=" * 70)
    print("MANUAL SQLITE CLI USAGE:")
    print("=" * 70)
    print("""
To use SQLite CLI manually:

1. Open terminal in the backend directory
2. Run: sqlite3 dev.db
3. You'll see: sqlite> prompt
4. Use these commands:

   .help                    - Show all available commands
   .tables                  - List all tables (like SHOW TABLES in MySQL)
   .schema                  - Show all table schemas
   .schema Users            - Show specific table schema (like DESCRIBE in MySQL)
   .headers on              - Show column headers
   .mode column             - Format output in columns
   .width 15 20 10          - Set column widths
   
   SELECT * FROM Users;     - Query data (same as MySQL)
   SELECT COUNT(*) FROM Medicine;  - Count records
   .indices                 - Show all indexes
   .foreignkeys             - Show foreign key constraints
   .quit                    - Exit SQLite

Example session:
   sqlite3 dev.db
   .headers on
   .mode column
   .tables
   SELECT * FROM Users LIMIT 5;
   .quit

MySQL vs SQLite equivalents:
   MySQL: SHOW DATABASES;     → SQLite: (one database file)
   MySQL: SHOW TABLES;        → SQLite: .tables
   MySQL: DESCRIBE table;     → SQLite: .schema table
   MySQL: SELECT * FROM...    → SQLite: SELECT * FROM... (same)
""")

if __name__ == "__main__":
    run_sqlite_commands()

