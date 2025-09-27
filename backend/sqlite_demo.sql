-- SQLite Command Demonstration Script
-- Run these commands one by one in sqlite3 CLI

-- 1. Show all tables
.tables

-- 2. Show schema for all tables
.schema

-- 3. Show schema for specific table (Users)
.schema Users

-- 4. Set display mode and headers
.headers on
.mode column
.width 15 15 15 15 10 10

-- 5. Show all users
SELECT * FROM Users;

-- 6. Show all medicines with prices
SELECT MedicineID, Name, Brand, Price FROM Medicine;

-- 7. Show stock levels
SELECT s.StockID, m.Name, s.QuantityAvailable, s.ExpiryDate 
FROM Stock s 
JOIN Medicine m ON s.MedicineID = m.MedicineID;

-- 8. Show recent sales
SELECT SalesID, InvoiceNumber, TotalAmount, CreatedAt 
FROM Sales 
ORDER BY CreatedAt DESC 
LIMIT 5;

-- 9. Show indexes
.indices

-- 10. Show foreign key constraints
.foreignkeys

-- 11. Count records in each table
SELECT 'Users' as TableName, COUNT(*) as RecordCount FROM Users
UNION ALL
SELECT 'Medicine', COUNT(*) FROM Medicine
UNION ALL
SELECT 'Stock', COUNT(*) FROM Stock
UNION ALL
SELECT 'Sales', COUNT(*) FROM Sales
UNION ALL
SELECT 'SalesItems', COUNT(*) FROM SalesItems;

