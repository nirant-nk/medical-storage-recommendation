#!/usr/bin/env python3
"""
Script to generate sample sales data for Six Sigma reports
This creates realistic sales patterns for better analytics
"""

import sqlite3
import random
from datetime import datetime, timedelta
from pathlib import Path

def generate_sample_sales():
    """Generate sample sales data for better Six Sigma reports"""
    
    db_path = Path("dev.db")
    
    if not db_path.exists():
        print("Error: dev.db not found.")
        return False
    
    try:
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()
        
        print("Generating sample sales data for Six Sigma reports...")
        
        # Get available medicines and stock
        cursor.execute("SELECT MedicineID, Name FROM Medicine LIMIT 5")
        medicines = cursor.fetchall()
        
        cursor.execute("SELECT StockID, MedicineID FROM Stock LIMIT 10")
        stock_items = cursor.fetchall()
        
        if not medicines or not stock_items:
            print("Error: No medicines or stock found. Please run setup_complete_database.py first.")
            return False
        
        # Generate sales for the last 60 days
        start_date = datetime.now() - timedelta(days=60)
        
        sales_count = 0
        for day in range(60):
            current_date = start_date + timedelta(days=day)
            
            # Generate 1-5 sales per day (more on weekdays)
            if current_date.weekday() < 5:  # Weekday
                daily_sales = random.randint(2, 5)
            else:  # Weekend
                daily_sales = random.randint(1, 3)
            
            for sale_num in range(daily_sales):
                # Create sale
                invoice_number = f"INV-{current_date.strftime('%Y%m%d')}-{sale_num+1:03d}"
                total_amount = random.uniform(50, 500)
                
                cursor.execute("""
                    INSERT INTO Sales (InvoiceNumber, TotalAmount, CreatedAt) 
                    VALUES (?, ?, ?)
                """, (invoice_number, total_amount, current_date.strftime('%Y-%m-%d %H:%M:%S')))
                
                sale_id = cursor.lastrowid
                
                # Add 1-4 items per sale
                num_items = random.randint(1, 4)
                for item_num in range(num_items):
                    # Select random medicine and stock
                    medicine_id = random.choice(medicines)[0]
                    stock_id = random.choice([s[0] for s in stock_items if s[1] == medicine_id])
                    
                    if stock_id:
                        quantity = random.randint(1, 5)
                        unit_price = random.uniform(10, 100)
                        total_price = quantity * unit_price
                        
                        cursor.execute("""
                            INSERT INTO SalesItems (SalesID, MedicineID, StockID, Quantity, UnitPrice, TotalPrice)
                            VALUES (?, ?, ?, ?, ?, ?)
                        """, (sale_id, medicine_id, stock_id, quantity, unit_price, total_price))
                
                sales_count += 1
        
        conn.commit()
        
        print(f"✅ Generated {sales_count} sample sales over 60 days")
        
        # Show summary
        cursor.execute("SELECT COUNT(*) FROM Sales")
        total_sales = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM SalesItems")
        total_items = cursor.fetchone()[0]
        
        cursor.execute("SELECT MedicineID, COUNT(*) FROM SalesItems GROUP BY MedicineID ORDER BY COUNT(*) DESC")
        print("\n📊 Sales Summary:")
        print(f"   Total Sales: {total_sales}")
        print(f"   Total Sales Items: {total_items}")
        print("   Top Selling Medicines:")
        for row in cursor.fetchall():
            medicine_name = next((m[1] for m in medicines if m[0] == row[0]), f"Medicine {row[0]}")
            print(f"     {medicine_name}: {row[1]} sales")
        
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
    print("🏥 Pharmacy DBMS - Sample Sales Data Generator")
    print("=" * 50)
    
    success = generate_sample_sales()
    
    if success:
        print("\n🎉 Sample sales data generated successfully!")
        print("You can now generate Six Sigma reports with meaningful data.")
    else:
        print("\n❌ Failed to generate sample sales data.")

if __name__ == "__main__":
    main()
