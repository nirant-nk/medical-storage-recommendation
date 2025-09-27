#!/usr/bin/env python3
"""
Script to load additional sample data into the Pharmacy DBMS
This script loads the additional sample data from db/additional_sample_data.sql
"""

import sqlite3
import sys
from pathlib import Path

def load_additional_data():
    """Load additional sample data into the SQLite database"""
    
    # Database path
    db_path = Path("dev.db")
    
    if not db_path.exists():
        print("Error: dev.db not found. Please run the main application first to create the database.")
        return False
    
    try:
        # Connect to SQLite database
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()
        
        print("Loading additional sample data...")
        
        # Load additional pharmacies
        cursor.execute("""
            INSERT OR IGNORE INTO Pharmacy (Name, City, State, Country, PhoneNumber, Email, LicenseNumber) VALUES
            ('HealthPlus Pharmacy', 'Mumbai', 'MH', 'India', '+91-9876543210', 'contact@healthplus.test', 'LIC-67890'),
            ('WellnessCare Pharmacy', 'Bengaluru', 'KA', 'India', '+91-9123456789', 'support@wellnesscare.test', 'LIC-54321')
        """)
        
        # Load additional users
        cursor.execute("""
x p            INSERT OR IGNORE INTO Users (Username, PasswordHash, FirstName, LastName, Role, is_active) VALUES
            ('pharma_alice', '$2b$12$ExampleHashAlice', 'Alice', 'Johnson', 'pharmacist', 1),
            ('pharma_bob',   '$2b$12$ExampleHashBob',   'Bob',   'Smith',   'pharmacist', 1),
            ('cashier_charlie', '$2b$12$ExampleHashCharlie', 'Charlie', 'Brown', 'cashier', 1),
            ('cashier_diana',   '$2b$12$ExampleHashDiana',   'Diana',  'Prince', 'cashier', 1)
        """)
        
        # Load patients
        cursor.execute("""
            INSERT OR IGNORE INTO Patients (FirstName, LastName, DateOfBirth, Gender, Address, PhoneNumber, Email) VALUES
            ('Rahul',    'Sharma', '1985-06-15', 'M', '123 MG Road, Pune',       '+91-9812345678', 'rahul.sharma@gmail.com'),
            ('Priya',    'Kumar',  '1992-11-30', 'F', '45 Park Street, Kolkata',  '+91-9123456780', 'priya.kumar@yahoo.com'),
            ('Sunil',    'Patel',  '1978-02-20', 'M', '72 Gandhi Nagar, Ahmedabad','+91-9876501234', 'sunil.patel@gmail.com'),
            ('Anita',    'Desai',  '2000-07-07', 'F', '89 MG Road, Bangalore',    '+91-9638527410', 'anita.desai@outlook.com'),
            ('Mohammed', 'Ali',    '1995-10-10', 'M', '12 Victoria Road, Mumbai', '+91-7765432109', 'mohammed.ali@example.com')
        """)
        
        # Load additional suppliers
        cursor.execute("""
            INSERT OR IGNORE INTO Suppliers (Name, ContactPerson, PhoneNumber, Email) VALUES
            ('MediPlus Distributors', 'Priya', '+91-8777777777', 'contact@mediplus.test'),
            ('HealthCorp Suppliers',  'Amit',  '+91-8666666666', 'sales@healthcorp.test')
        """)
        
        # Load additional medicines
        cursor.execute("""
            INSERT OR IGNORE INTO Medicine (Name, GenericName, Brand, Price) VALUES
            ('Ibuprofen 200mg',   'Ibuprofen',   'HealWell',   3.00),
            ('Cetirizine 10mg',   'Cetirizine',  'AllerFree',  1.50),
            ('Azithromycin 500mg','Azithromycin','ZyBiotic',   12.00),
            ('Vitamin C 1000mg',  'Ascorbic Acid','NutriVits', 8.00),
            ('Metformin 500mg',   'Metformin',   'GlucoCare',  10.00),
            ('Omeprazole 20mg',   'Omeprazole',  'AcidAway',   6.00),
            ('Diclofenac 50mg',   'Diclofenac',  'PainAway',   4.00)
        """)
        
        # Load stock batches
        cursor.execute("""
            INSERT OR IGNORE INTO Stock (MedicineID, SupplierID, BatchNumber, QuantityAvailable, ReorderLevel, ExpiryDate, UnitCost) VALUES
            (4, 2,  'M4A', 388,  93, '2026-08-29', 7.19),
            (4, 3,  'M4B', 181,  92, '2026-09-11', 11.62),
            (5, 2,  'M5A', 411,  33, '2026-02-02', 1.82),
            (5, 1,  'M5B', 341,  19, '2026-10-04', 1.82),
            (6, 3,  'M6A', 462,  57, '2026-04-27', 4.48),
            (6, 3,  'M6B', 180,  32, '2026-05-10', 10.06),
            (7, 2,  'M7A', 162,  47, '2026-11-15', 2.95),
            (7, 2,  'M7B', 320,  39, '2026-09-12', 9.25),
            (8, 1,  'M8A', 267,  46, '2026-05-21', 4.61),
            (8, 1,  'M8B', 220,  66, '2026-07-02', 9.84),
            (9, 1,  'M9A', 448,  46, '2026-07-01', 3.72),
            (9, 3,  'M9B', 291,  68, '2026-02-16', 6.86),
            (10, 1, 'M10A', 461,  24, '2026-03-21', 2.13),
            (10, 2, 'M10B', 288,  80, '2026-06-06', 4.12)
        """)
        
        # Load sales transactions
        cursor.execute("""
            INSERT OR IGNORE INTO Sales (InvoiceNumber, TotalAmount, CreatedAt) VALUES
            ('INV2025101', 119.0, '2025-01-15 10:30:00'),
            ('INV2025102', 30.0, '2025-01-15 11:15:00'),
            ('INV2025103', 27.0, '2025-01-15 14:20:00'),
            ('INV2025104', 52.0, '2025-01-15 16:45:00')
        """)
        
        # Load sales items
        cursor.execute("""
            INSERT OR IGNORE INTO SalesItems (SalesID, MedicineID, StockID, Quantity, UnitPrice, TotalPrice) VALUES
            (1,  8, 13, 5,  10.0, 50.0),
            (1,  3,  3, 1,  45.0, 45.0),
            (1,  9, 15, 4,   6.0, 24.0),
            (2, 10, 17, 5,   4.0, 20.0),
            (2,  1,  1, 4,   2.5, 10.0),
            (3,  6,  8, 1,  12.0, 12.0),
            (3,  4,  5, 5,   3.0, 15.0),
            (4,  6,  9, 1,  12.0, 12.0),
            (4, 10, 16, 5,   4.0, 20.0),
            (4,  2,  2, 4,   5.0, 20.0)
        """)
        
        # Load purchases
        cursor.execute("""
            INSERT OR IGNORE INTO Purchases (SupplierID, PharmacyID, TotalAmount, Status) VALUES
            (3, 2, 1361.0, 'cancelled'),
            (3, 1, 3850.5, 'ordered'),
            (3, 1, 1908.5, 'received')
        """)
        
        # Load purchase items
        cursor.execute("""
            INSERT OR IGNORE INTO PurchaseItems (PurchaseID, MedicineID, BatchNumber, Quantity, UnitCost, ExpiryDate) VALUES
            (1, 10, 'PO1-10-1', 200, 4.0,  '2027-02-17'),
            (1,  4, 'PO1-4-2',  187, 3.0,  '2027-07-16'),
            (2,  4, 'PO2-4-1',  154, 3.0,  '2027-08-28'),
            (2,  6, 'PO2-6-2',  116, 12.0, '2027-06-03'),
            (2,  8, 'PO2-8-3',  171, 10.0, '2027-07-17'),
            (2,  5, 'PO2-5-4',  191, 1.5,  '2026-05-02'),
            (3,  5, 'PO3-5-1',   61, 1.5,  '2026-12-16'),
            (3, 10, 'PO3-10-2', 173, 4.0,  '2026-07-20'),
            (3,  9, 'PO3-9-3',  105, 6.0,  '2027-09-04'),
            (3,  4, 'PO3-4-4',  165, 3.0,  '2026-04-04')
        """)
        
        # Commit all changes
        conn.commit()
        
        print("✅ Additional sample data loaded successfully!")
        
        # Show summary of loaded data
        cursor.execute("SELECT COUNT(*) FROM Pharmacy")
        pharmacy_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM Users")
        user_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM Patients")
        patient_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM Suppliers")
        supplier_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM Medicine")
        medicine_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM Stock")
        stock_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM Sales")
        sales_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM SalesItems")
        sales_items_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM Purchases")
        purchases_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM PurchaseItems")
        purchase_items_count = cursor.fetchone()[0]
        
        print("\n📊 Database Summary:")
        print(f"   Pharmacies: {pharmacy_count}")
        print(f"   Users: {user_count}")
        print(f"   Patients: {patient_count}")
        print(f"   Suppliers: {supplier_count}")
        print(f"   Medicines: {medicine_count}")
        print(f"   Stock Batches: {stock_count}")
        print(f"   Sales: {sales_count}")
        print(f"   Sales Items: {sales_items_count}")
        print(f"   Purchases: {purchases_count}")
        print(f"   Purchase Items: {purchase_items_count}")
        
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
    print("🏥 Pharmacy DBMS - Additional Sample Data Loader")
    print("=" * 50)
    
    success = load_additional_data()
    
    if success:
        print("\n🎉 All additional sample data has been loaded successfully!")
        print("You can now test the application with the extended dataset.")
    else:
        print("\n❌ Failed to load additional sample data.")
        sys.exit(1)

if __name__ == "__main__":
    main()
