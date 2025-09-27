#!/usr/bin/env python3
"""
Database backup script for Pharmacy Management System
Creates daily backups of the database
"""

import os
import sys
import shutil
from datetime import datetime
import subprocess
from pathlib import Path

# Add backend to path
sys.path.append(str(Path(__file__).parent.parent / "backend"))

from app.config import settings

def backup_sqlite():
    """Backup SQLite database"""
    db_path = "dev.db"
    if not os.path.exists(db_path):
        print(f"Database file {db_path} not found")
        return False
    
    # Create backup directory
    backup_dir = Path("backups")
    backup_dir.mkdir(exist_ok=True)
    
    # Generate backup filename with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_filename = f"pharmacy_backup_{timestamp}.db"
    backup_path = backup_dir / backup_filename
    
    try:
        # Copy database file
        shutil.copy2(db_path, backup_path)
        print(f"SQLite backup created: {backup_path}")
        return True
    except Exception as e:
        print(f"Error creating SQLite backup: {e}")
        return False

def backup_mysql():
    """Backup MySQL database"""
    # Extract database info from DATABASE_URL
    db_url = settings.database_url
    if not db_url.startswith("mysql"):
        print("Not a MySQL database, skipping MySQL backup")
        return False
    
    # Parse connection string
    # mysql+pymysql://user:password@host:port/database
    parts = db_url.replace("mysql+pymysql://", "").split("/")
    if len(parts) < 2:
        print("Invalid MySQL connection string")
        return False
    
    connection_part = parts[0]
    database = parts[1]
    
    if "@" in connection_part:
        auth, host_port = connection_part.split("@")
        if ":" in auth:
            user, password = auth.split(":")
        else:
            user = auth
            password = ""
    else:
        user = "root"
        password = ""
        host_port = connection_part
    
    if ":" in host_port:
        host, port = host_port.split(":")
    else:
        host = host_port
        port = "3306"
    
    # Create backup directory
    backup_dir = Path("backups")
    backup_dir.mkdir(exist_ok=True)
    
    # Generate backup filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_filename = f"pharmacy_mysql_backup_{timestamp}.sql"
    backup_path = backup_dir / backup_filename
    
    try:
        # Create mysqldump command
        cmd = [
            "mysqldump",
            f"--host={host}",
            f"--port={port}",
            f"--user={user}",
            f"--password={password}",
            "--single-transaction",
            "--routines",
            "--triggers",
            database
        ]
        
        # Execute backup
        with open(backup_path, 'w') as f:
            result = subprocess.run(cmd, stdout=f, stderr=subprocess.PIPE, text=True)
        
        if result.returncode == 0:
            print(f"MySQL backup created: {backup_path}")
            return True
        else:
            print(f"Error creating MySQL backup: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"Error creating MySQL backup: {e}")
        return False

def cleanup_old_backups(keep_days=30):
    """Remove backup files older than specified days"""
    backup_dir = Path("backups")
    if not backup_dir.exists():
        return
    
    cutoff_date = datetime.now().timestamp() - (keep_days * 24 * 60 * 60)
    
    for backup_file in backup_dir.iterdir():
        if backup_file.is_file() and backup_file.stat().st_mtime < cutoff_date:
            try:
                backup_file.unlink()
                print(f"Removed old backup: {backup_file}")
            except Exception as e:
                print(f"Error removing old backup {backup_file}: {e}")

def main():
    """Main backup function"""
    print(f"Starting database backup at {datetime.now()}")
    
    # Determine database type and backup accordingly
    if settings.database_url.startswith("sqlite"):
        success = backup_sqlite()
    elif settings.database_url.startswith("mysql"):
        success = backup_mysql()
    else:
        print(f"Unsupported database type: {settings.database_url}")
        success = False
    
    if success:
        # Cleanup old backups
        cleanup_old_backups()
        print("Backup completed successfully")
    else:
        print("Backup failed")
        sys.exit(1)

if __name__ == "__main__":
    main()
