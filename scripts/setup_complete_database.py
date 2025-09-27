#!/usr/bin/env python3
"""
Script to set up the complete database schema for Pharmacy DBMS
This script creates all required tables and loads sample data
"""

import sqlite3
import sys
from pathlib import Path

def create_complete_schema():
    """Create the complete database schema"""
    
    # Database path
    db_path = Path("dev.db")
    
    try:
        # Connect to SQLite database
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()
        
        print("Creating complete database schema...")
        
        # Create Pharmacy table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Pharmacy (
                PharmacyID INTEGER PRIMARY KEY AUTOINCREMENT,
                Name VARCHAR(200) NOT NULL,
                AddressLine1 VARCHAR(255),
                AddressLine2 VARCHAR(255),
                City VARCHAR(100),
                State VARCHAR(100),
                Country VARCHAR(100),
                PinCode VARCHAR(20),
                PhoneNumber VARCHAR(30),
                Email VARCHAR(150),
                LicenseNumber VARCHAR(100),
                OperatingHours VARCHAR(100),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create Users table (if not exists)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Users (
                UserID INTEGER PRIMARY KEY AUTOINCREMENT,
                Username VARCHAR(50) UNIQUE NOT NULL,
                PasswordHash VARCHAR(255) NOT NULL,
                FirstName VARCHAR(100),
                LastName VARCHAR(100),
                Role VARCHAR(20) NOT NULL DEFAULT 'pharmacist',
                PhoneNumber VARCHAR(30),
                Email VARCHAR(150),
                DateOfBirth DATE,
                Address VARCHAR(255),
                HireDate DATE,
                Salary DECIMAL(12,2),
                is_active BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create Patients table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Patients (
                PatientID INTEGER PRIMARY KEY AUTOINCREMENT,
                FirstName VARCHAR(100),
                LastName VARCHAR(100),
                DateOfBirth DATE,
                Gender VARCHAR(1) DEFAULT 'O',
                Address VARCHAR(255),
                PhoneNumber VARCHAR(30),
                Email VARCHAR(150),
                MedicalHistory TEXT,
                Allergies TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create Suppliers table (if not exists)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Suppliers (
                SupplierID INTEGER PRIMARY KEY AUTOINCREMENT,
                Name VARCHAR(200) NOT NULL,
                ContactPerson VARCHAR(100),
                Address TEXT,
                PhoneNumber VARCHAR(30),
                Email VARCHAR(150),
                SupplierLicenseNumber VARCHAR(100),
                BankDetails TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create Medicine table (if not exists)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Medicine (
                MedicineID INTEGER PRIMARY KEY AUTOINCREMENT,
                Name VARCHAR(200) NOT NULL,
                GenericName VARCHAR(200),
                Brand VARCHAR(100),
                DosageForm VARCHAR(50),
                Strength VARCHAR(50),
                Manufacturer VARCHAR(200),
                Price DECIMAL(10,2) NOT NULL,
                Description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create Stock table (if not exists)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Stock (
                StockID INTEGER PRIMARY KEY AUTOINCREMENT,
                MedicineID INTEGER NOT NULL,
                SupplierID INTEGER NOT NULL,
                BatchNumber VARCHAR(50) NOT NULL,
                QuantityAvailable INTEGER NOT NULL DEFAULT 0,
                ReorderLevel INTEGER NOT NULL DEFAULT 10,
                LastRestockedDate DATE,
                ExpiryDate DATE,
                UnitCost DECIMAL(10,2),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (MedicineID) REFERENCES Medicine(MedicineID),
                FOREIGN KEY (SupplierID) REFERENCES Suppliers(SupplierID)
            )
        """)
        
        # Create Sales table (if not exists)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Sales (
                SalesID INTEGER PRIMARY KEY AUTOINCREMENT,
                PharmacyID INTEGER,
                EmployeeID INTEGER,
                PatientID INTEGER,
                InvoiceNumber VARCHAR(50) UNIQUE NOT NULL,
                TotalAmount DECIMAL(10,2) NOT NULL,
                PaymentMethod VARCHAR(20) DEFAULT 'cash',
                CreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (PharmacyID) REFERENCES Pharmacy(PharmacyID),
                FOREIGN KEY (EmployeeID) REFERENCES Users(EmployeeID),
                FOREIGN KEY (PatientID) REFERENCES Patients(PatientID)
            )
        """)
        
        # Create SalesItems table (if not exists)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS SalesItems (
                SalesItemID INTEGER PRIMARY KEY AUTOINCREMENT,
                SalesID INTEGER NOT NULL,
                MedicineID INTEGER NOT NULL,
                StockID INTEGER NOT NULL,
                Quantity INTEGER NOT NULL,
                UnitPrice DECIMAL(10,2) NOT NULL,
                TotalPrice DECIMAL(10,2) NOT NULL,
                FOREIGN KEY (SalesID) REFERENCES Sales(SalesID),
                FOREIGN KEY (MedicineID) REFERENCES Medicine(MedicineID),
                FOREIGN KEY (StockID) REFERENCES Stock(StockID)
            )
        """)
        
        # Create Purchases table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Purchases (
                PurchaseID INTEGER PRIMARY KEY AUTOINCREMENT,
                SupplierID INTEGER NOT NULL,
                PharmacyID INTEGER NOT NULL,
                TotalAmount DECIMAL(10,2) NOT NULL,
                Status VARCHAR(20) DEFAULT 'ordered',
                OrderDate DATE DEFAULT CURRENT_DATE,
                ExpectedDeliveryDate DATE,
                ReceivedDate DATE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (SupplierID) REFERENCES Suppliers(SupplierID),
                FOREIGN KEY (PharmacyID) REFERENCES Pharmacy(PharmacyID)
            )
        """)
        
        # Create PurchaseItems table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS PurchaseItems (
                PurchaseItemID INTEGER PRIMARY KEY AUTOINCREMENT,
                PurchaseID INTEGER NOT NULL,
                MedicineID INTEGER NOT NULL,
                BatchNumber VARCHAR(50),
                Quantity INTEGER NOT NULL,
                UnitCost DECIMAL(10,2) NOT NULL,
                ExpiryDate DATE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (PurchaseID) REFERENCES Purchases(PurchaseID),
                FOREIGN KEY (MedicineID) REFERENCES Medicine(MedicineID)
            )
        """)
        
        # Create AuditLog table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS AuditLog (
                AuditID INTEGER PRIMARY KEY AUTOINCREMENT,
                TableName VARCHAR(50) NOT NULL,
                RecordID INTEGER NOT NULL,
                Action VARCHAR(20) NOT NULL,
                OldValues TEXT,
                NewValues TEXT,
                UserID INTEGER,
                Timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (UserID) REFERENCES Users(EmployeeID)
            )
        """)
        
        # Commit schema changes
        conn.commit()
        print("✅ Complete database schema created successfully!")
        
        return True
        
    except sqlite3.Error as e:
        print(f"❌ Database error: {e}")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    finally:
        if conn:
            conn.close()

def load_sample_data():
    """Load sample data into the database"""
    
    db_path = Path("dev.db")
    
    try:
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()
        
        print("Loading sample data...")
        
        # Insert default pharmacy
        cursor.execute("""
            INSERT OR IGNORE INTO Pharmacy (Name, City, State, Country, PhoneNumber, Email, LicenseNumber) VALUES
            ('Main Pharmacy', 'Mumbai', 'MH', 'India', '+91-9876543210', 'contact@mainpharmacy.test', 'LIC-12345')
        """)
        
        # Insert admin user (if not exists)
        cursor.execute("""
            INSERT OR IGNORE INTO Users (Username, PasswordHash, FirstName, LastName, Role, is_active) VALUES
            ('admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/HS.s8i2', 'Admin', 'User', 'admin', 1)
        """)
        
        # Insert sample suppliers
        cursor.execute("""
            INSERT OR IGNORE INTO Suppliers (Name, ContactPerson, PhoneNumber, Email) VALUES
            ('MedSupply Co', 'John Doe', '+91-9876543210', 'contact@medsupply.test'),
            ('Health Distributors', 'Jane Smith', '+91-9123456789', 'sales@healthdist.test')
        """)
        
        # Insert sample medicines
        cursor.execute("""
            INSERT OR IGNORE INTO Medicine (Name, GenericName, Brand, Price) VALUES
            ('Paracetamol 500mg', 'Paracetamol', 'PainRelief', 2.50),
            ('Amoxicillin 250mg', 'Amoxicillin', 'AntiBiotic', 15.00),
            ('Aspirin 100mg', 'Aspirin', 'HeartCare', 1.00)
        """)
        
        # Insert sample stock
        cursor.execute("""
            INSERT OR IGNORE INTO Stock (MedicineID, SupplierID, BatchNumber, QuantityAvailable, ReorderLevel, ExpiryDate, UnitCost) VALUES
            (1, 1, 'P001', 100, 20, '2026-01-01', 2.00),
            (2, 2, 'A001', 50, 10, '2026-01-01', 12.00),
            (3, 1, 'AS001', 200, 30, '2026-01-01', 0.80)
        """)
        
        conn.commit()
        print("✅ Sample data loaded successfully!")
        
        return True
        
    except sqlite3.Error as e:
        print(f"❌ Database error: {e}")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    finally:
        if conn:
            conn.close()

def main():
    """Main function"""
    print("🏥 Pharmacy DBMS - Complete Database Setup")
    print("=" * 50)
    
    # Create schema
    if not create_complete_schema():
        sys.exit(1)
    
    # Load sample data
    if not load_sample_data():
        sys.exit(1)
    
    print("\n🎉 Complete database setup finished successfully!")
    print("You can now run the application with the full database schema.")

if __name__ == "__main__":
    main()
