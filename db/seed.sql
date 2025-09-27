USE pharmacy_db;

INSERT INTO Pharmacy (Name, City, State, Country, PhoneNumber, Email, LicenseNumber)
VALUES ('SCE Pharmacy', 'Pune', 'MH', 'India', '+91-9999999999', 'info@scepharma.test', 'LIC-12345');

INSERT INTO Users (Username, PasswordHash, FirstName, LastName, Role, Email, is_active)
VALUES ('admin', '$2b$12$Q1nF5f7nYw2a1e2m0H1HBu0oQv1bE7xJ1sZfGkKc2p7lFjQj1z7r6', 'System', 'Admin', 'admin', 'admin@scepharma.test', 1);
-- The above hash corresponds to password: Admin@123 (bcrypt $2b$12)

INSERT INTO Suppliers (Name, ContactPerson, PhoneNumber, Email)
VALUES ('Acme Med Supply', 'Ravi', '+91-8888888888', 'sales@acmemed.test');

INSERT INTO Medicine (Name, GenericName, Brand, DosageForm, Strength, Manufacturer, Price)
VALUES 
('Paracetamol 500mg', 'Paracetamol', 'Acme', 'tablet', '500mg', 'Acme Labs', 2.50),
('Amoxicillin 250mg', 'Amoxicillin', 'BetaPharma', 'capsule', '250mg', 'BetaPharma', 5.00),
('Cough Syrup 100ml', 'Dextromethorphan', 'CoughAway', 'syrup', '100ml', 'CoughAway', 45.00);

INSERT INTO Stock (MedicineID, SupplierID, BatchNumber, QuantityAvailable, ReorderLevel, LastRestockedDate, ExpiryDate, UnitCost)
VALUES 
(1, 1, 'P500-A', 500, 100, CURDATE(), DATE_ADD(CURDATE(), INTERVAL 18 MONTH), 1.20),
(2, 1, 'AMX250-B', 300, 60, CURDATE(), DATE_ADD(CURDATE(), INTERVAL 12 MONTH), 3.20),
(3, 1, 'CS100-C', 200, 40, CURDATE(), DATE_ADD(CURDATE(), INTERVAL 10 MONTH), 30.00);


