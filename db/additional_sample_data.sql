-- Additional sample data for Pharmacy DBMS
-- This file contains extended sample data for testing and demonstration

-- Pharmacy (add more branches)
INSERT INTO Pharmacy (Name, City, State, Country, PhoneNumber, Email, LicenseNumber) VALUES
('HealthPlus Pharmacy', 'Mumbai', 'MH', 'India', '+91-9876543210', 'contact@healthplus.test', 'LIC-67890'),
('WellnessCare Pharmacy', 'Bengaluru', 'KA', 'India', '+91-9123456789', 'support@wellnesscare.test', 'LIC-54321');

-- Users (add pharmacists and cashiers)
INSERT INTO Users (Username, PasswordHash, FirstName, LastName, Role, Email, is_active) VALUES
('pharma_alice', '$2b$12$ExampleHashAlice', 'Alice', 'Johnson', 'pharmacist', 'alice.johnson@testmail.com', 1),
('pharma_bob',   '$2b$12$ExampleHashBob',   'Bob',   'Smith',   'pharmacist', 'bob.smith@testmail.com', 1),
('cashier_charlie', '$2b$12$ExampleHashCharlie', 'Charlie', 'Brown', 'cashier', 'charlie.brown@testmail.com', 1),
('cashier_diana',   '$2b$12$ExampleHashDiana',   'Diana',  'Prince', 'cashier', 'diana.prince@testmail.com', 1);

-- Patients (add sample patients)
INSERT INTO Patients (FirstName, LastName, DateOfBirth, Gender, Address, PhoneNumber, Email) VALUES
('Rahul',    'Sharma', '1985-06-15', 'M', '123 MG Road, Pune',       '+91-9812345678', 'rahul.sharma@gmail.com'),
('Priya',    'Kumar',  '1992-11-30', 'F', '45 Park Street, Kolkata',  '+91-9123456780', 'priya.kumar@yahoo.com'),
('Sunil',    'Patel',  '1978-02-20', 'M', '72 Gandhi Nagar, Ahmedabad','+91-9876501234', 'sunil.patel@gmail.com'),
('Anita',    'Desai',  '2000-07-07', 'F', '89 MG Road, Bangalore',    '+91-9638527410', 'anita.desai@outlook.com'),
('Mohammed', 'Ali',    '1995-10-10', 'M', '12 Victoria Road, Mumbai', '+91-7765432109', 'mohammed.ali@example.com');

-- Suppliers (add more suppliers)
INSERT INTO Suppliers (Name, ContactPerson, Address, PhoneNumber, Email, SupplierLicenseNumber, BankDetails) VALUES
('MediPlus Distributors', 'Priya', '45 Health St, Delhi',   '+91-8777777777', 'contact@mediplus.test', 'LIC-1002', 'Bank A/C 2345678901'),
('HealthCorp Suppliers',  'Amit',  '89 Pharma Lane, Mumbai', '+91-8666666666', 'sales@healthcorp.test',   'LIC-1003', 'Bank A/C 3456789012');

-- Medicine (add more medicines)
INSERT INTO Medicine (Name, GenericName, Brand, DosageForm, Strength, Manufacturer, Price) VALUES
('Ibuprofen 200mg',   'Ibuprofen',   'HealWell',   'tablet',  '200mg',  'HealWell Pharma',   3.00),
('Cetirizine 10mg',   'Cetirizine',  'AllerFree',  'tablet',  '10mg',   'AllerFree Pharma',  1.50),
('Azithromycin 500mg','Azithromycin','ZyBiotic',   'tablet',  '500mg',  'ZyBiotic Labs',    12.00),
('Vitamin C 1000mg',  'Ascorbic Acid','NutriVits',  'tablet',  '1000mg', 'NutriVits',        8.00),
('Metformin 500mg',   'Metformin',   'GlucoCare',  'tablet',  '500mg',  'GlucoCare',        10.00),
('Omeprazole 20mg',   'Omeprazole',  'AcidAway',   'capsule', '20mg',   'AcidAway Labs',    6.00),
('Diclofenac 50mg',   'Diclofenac',  'PainAway',   'tablet',  '50mg',   'PainAway Pharma',  4.00);

-- Stock (add batches for new medicines)
INSERT INTO Stock (MedicineID, SupplierID, BatchNumber, QuantityAvailable, ReorderLevel, LastRestockedDate, ExpiryDate, UnitCost) VALUES
(4, 2,  'M4A', 388,  93, '2025-08-29', '2026-08-29', 7.19),
(4, 3,  'M4B', 181,  92, '2025-09-08', '2026-09-11', 11.62),
(5, 2,  'M5A', 411,  33, '2025-09-11', '2026-02-02', 1.82),
(5, 1,  'M5B', 341,  19, '2025-09-11', '2026-10-04', 1.82),
(6, 3,  'M6A', 462,  57, '2025-08-19', '2026-04-27', 4.48),
(6, 3,  'M6B', 180,  32, '2025-08-23', '2026-05-10', 10.06),
(7, 2,  'M7A', 162,  47, '2025-08-31', '2026-11-15', 2.95),
(7, 2,  'M7B', 320,  39, '2025-09-04', '2026-09-12', 9.25),
(8, 1,  'M8A', 267,  46, '2025-09-05', '2026-05-21', 4.61),
(8, 1,  'M8B', 220,  66, '2025-09-12', '2026-07-02', 9.84),
(9, 1,  'M9A', 448,  46, '2025-08-19', '2026-07-01', 3.72),
(9, 3,  'M9B', 291,  68, '2025-08-15', '2026-02-16', 6.86),
(10, 1, 'M10A', 461,  24, '2025-09-01', '2026-03-21', 2.13),
(10, 2, 'M10B', 288,  80, '2025-08-13', '2026-06-06', 4.12);

-- Sales (sample transactions)
INSERT INTO Sales (PharmacyID, EmployeeID, PatientID, InvoiceNumber, TotalAmount, PaymentMethod) VALUES
(2, 2, 2, 'INV2025101', 119.0, 'cash'),
(3, 5, 3, 'INV2025102', 30.0, 'card'),
(2, 2, 1, 'INV2025103', 27.0, 'cash'),
(3, 2, 1, 'INV2025104', 52.0, 'insurance');

-- SalesItems (items sold in each sale)
INSERT INTO SalesItems (SalesID, MedicineID, StockID, Quantity, UnitPrice, TotalPrice) VALUES
(1,  8, 13, 5,  10.0, 50.0),
(1,  3,  3, 1,  45.0, 45.0),
(1,  9, 15, 4,   6.0, 24.0),
(2, 10, 17, 5,   4.0, 20.0),
(2,  1,  1, 4,   2.5, 10.0),
(3,  6,  8, 1,  12.0, 12.0),
(3,  4,  5, 5,   3.0, 15.0),
(4,  6,  9, 1,  12.0, 12.0),
(4, 10, 16, 5,   4.0, 20.0),
(4,  2,  2, 4,   5.0, 20.0);

-- Purchases (restocking orders)
INSERT INTO Purchases (SupplierID, PharmacyID, TotalAmount, Status) VALUES
(3, 2, 1361.0, 'cancelled'),
(3, 1, 3850.5, 'ordered'),
(3, 1, 1908.5, 'received');

-- PurchaseItems (items ordered in each purchase)
INSERT INTO PurchaseItems (PurchaseID, MedicineID, BatchNumber, Quantity, UnitCost, ExpiryDate) VALUES
(1, 10, 'PO1-10-1', 200, 4.0,  '2027-02-17'),
(1,  4, 'PO1-4-2',  187, 3.0,  '2027-07-16'),
(2,  4, 'PO2-4-1',  154, 3.0,  '2027-08-28'),
(2,  6, 'PO2-6-2',  116, 12.0, '2027-06-03'),
(2,  8, 'PO2-8-3',  171, 10.0, '2027-07-17'),
(2,  5, 'PO2-5-4',  191, 1.5,  '2026-05-02'),
(3,  5, 'PO3-5-1',   61, 1.5,  '2026-12-16'),
(3, 10, 'PO3-10-2', 173, 4.0,  '2026-07-20'),
(3,  9, 'PO3-9-3',  105, 6.0,  '2027-09-04'),
(3,  4, 'PO3-4-4',  165, 3.0,  '2026-04-04');
