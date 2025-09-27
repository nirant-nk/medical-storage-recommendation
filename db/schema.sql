-- Schema for Pharmacy DBMS
CREATE DATABASE IF NOT EXISTS pharmacy_db CHARACTER SET = 'utf8mb4' COLLATE = 'utf8mb4_unicode_ci';
USE pharmacy_db;

-- Pharmacy
CREATE TABLE Pharmacy (
  PharmacyID INT AUTO_INCREMENT PRIMARY KEY,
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
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- Users / Employees
CREATE TABLE Users (
  EmployeeID INT AUTO_INCREMENT PRIMARY KEY,
  Username VARCHAR(100) UNIQUE NOT NULL,
  PasswordHash VARCHAR(200) NOT NULL,
  FirstName VARCHAR(100),
  LastName VARCHAR(100),
  Role ENUM('admin','pharmacist','cashier') NOT NULL,
  PhoneNumber VARCHAR(30),
  Email VARCHAR(150),
  DateOfBirth DATE,
  Address VARCHAR(255),
  HireDate DATE,
  Salary DECIMAL(12,2),
  is_active TINYINT(1) DEFAULT 1,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_role (Role)
) ENGINE=InnoDB;

-- Patients (optional)
CREATE TABLE Patients (
  PatientID INT AUTO_INCREMENT PRIMARY KEY,
  FirstName VARCHAR(100),
  LastName VARCHAR(100),
  DateOfBirth DATE,
  Gender ENUM('M','F','O') DEFAULT 'O',
  Address VARCHAR(255),
  PhoneNumber VARCHAR(30),
  Email VARCHAR(150),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- Supplier
CREATE TABLE Suppliers (
  SupplierID INT AUTO_INCREMENT PRIMARY KEY,
  Name VARCHAR(200) NOT NULL,
  ContactPerson VARCHAR(150),
  Address VARCHAR(255),
  PhoneNumber VARCHAR(30),
  Email VARCHAR(150),
  SupplierLicenseNumber VARCHAR(100),
  BankDetails VARCHAR(255),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- Medicine (catalog)
CREATE TABLE Medicine (
  MedicineID INT AUTO_INCREMENT PRIMARY KEY,
  Name VARCHAR(255) NOT NULL,
  GenericName VARCHAR(255),
  Brand VARCHAR(200),
  DosageForm VARCHAR(100),
  Strength VARCHAR(50),
  Manufacturer VARCHAR(200),
  Price DECIMAL(10,2),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_med_name (Name)
) ENGINE=InnoDB;

-- Stock (per batch)
CREATE TABLE Stock (
  StockID INT AUTO_INCREMENT PRIMARY KEY,
  MedicineID INT NOT NULL,
  SupplierID INT,
  BatchNumber VARCHAR(100),
  QuantityAvailable INT DEFAULT 0,
  ReorderLevel INT DEFAULT 0,
  LastRestockedDate DATE,
  ExpiryDate DATE,
  UnitCost DECIMAL(10,2),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (MedicineID) REFERENCES Medicine(MedicineID) ON DELETE CASCADE,
  FOREIGN KEY (SupplierID) REFERENCES Suppliers(SupplierID) ON DELETE SET NULL,
  INDEX idx_stock_med (MedicineID),
  INDEX idx_stock_expiry (ExpiryDate)
) ENGINE=InnoDB;

-- Sales (transaction header)
CREATE TABLE Sales (
  SalesID BIGINT AUTO_INCREMENT PRIMARY KEY,
  PharmacyID INT,
  EmployeeID INT,
  PatientID INT,
  InvoiceNumber VARCHAR(100) UNIQUE,
  TotalAmount DECIMAL(12,2),
  PaymentMethod ENUM('cash','card','upi','insurance') DEFAULT 'cash',
  CreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (PharmacyID) REFERENCES Pharmacy(PharmacyID) ON DELETE SET NULL,
  FOREIGN KEY (EmployeeID) REFERENCES Users(EmployeeID) ON DELETE SET NULL,
  FOREIGN KEY (PatientID) REFERENCES Patients(PatientID) ON DELETE SET NULL,
  INDEX idx_sales_time (CreatedAt)
) ENGINE=InnoDB;

-- Sales Items (line items)
CREATE TABLE SalesItems (
  SalesItemID BIGINT AUTO_INCREMENT PRIMARY KEY,
  SalesID BIGINT NOT NULL,
  MedicineID INT NOT NULL,
  StockID INT,
  Quantity INT NOT NULL,
  UnitPrice DECIMAL(10,2) NOT NULL,
  TotalPrice DECIMAL(12,2) NOT NULL,
  FOREIGN KEY (SalesID) REFERENCES Sales(SalesID) ON DELETE CASCADE,
  FOREIGN KEY (MedicineID) REFERENCES Medicine(MedicineID) ON DELETE RESTRICT,
  FOREIGN KEY (StockID) REFERENCES Stock(StockID) ON DELETE SET NULL,
  INDEX idx_salesitem_sales (SalesID),
  INDEX idx_salesitem_med (MedicineID)
) ENGINE=InnoDB;

-- Purchase Orders / Restock (optional)
CREATE TABLE Purchases (
  PurchaseID BIGINT AUTO_INCREMENT PRIMARY KEY,
  SupplierID INT,
  PharmacyID INT,
  CreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  TotalAmount DECIMAL(12,2),
  Status ENUM('ordered','received','cancelled') DEFAULT 'ordered',
  FOREIGN KEY (SupplierID) REFERENCES Suppliers(SupplierID),
  FOREIGN KEY (PharmacyID) REFERENCES Pharmacy(PharmacyID)
) ENGINE=InnoDB;

CREATE TABLE PurchaseItems (
  PurchaseItemID BIGINT AUTO_INCREMENT PRIMARY KEY,
  PurchaseID BIGINT,
  MedicineID INT,
  BatchNumber VARCHAR(100),
  Quantity INT,
  UnitCost DECIMAL(10,2),
  ExpiryDate DATE,
  FOREIGN KEY (PurchaseID) REFERENCES Purchases(PurchaseID) ON DELETE CASCADE,
  FOREIGN KEY (MedicineID) REFERENCES Medicine(MedicineID) ON DELETE RESTRICT
) ENGINE=InnoDB;

-- Audit log
CREATE TABLE AuditLog (
  AuditID BIGINT AUTO_INCREMENT PRIMARY KEY,
  EventType VARCHAR(100),
  Entity VARCHAR(100),
  EntityID VARCHAR(100),
  ActorID INT,
  Details JSON,
  CreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_audit_time (CreatedAt)
) ENGINE=InnoDB;


