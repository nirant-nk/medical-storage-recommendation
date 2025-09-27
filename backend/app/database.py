from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from .config import settings


connect_args = {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}
engine = create_engine(settings.database_url, pool_pre_ping=True, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def ensure_minimal_schema():
    if settings.database_url.startswith("sqlite"):
        with engine.begin() as conn:
            conn.execute(text(
                """
                CREATE TABLE IF NOT EXISTS Users (
                  EmployeeID INTEGER PRIMARY KEY AUTOINCREMENT,
                  Username VARCHAR(100) UNIQUE NOT NULL,
                  PasswordHash VARCHAR(200) NOT NULL,
                  FirstName VARCHAR(100),
                  LastName VARCHAR(100),
                  Role VARCHAR(50) NOT NULL,
                  PhoneNumber VARCHAR(30),
                  Email VARCHAR(150),
                  is_active TINYINT DEFAULT 1,
                  created_at TEXT DEFAULT (datetime('now'))
                );
                """
            ))
            conn.execute(text(
                """
                CREATE TABLE IF NOT EXISTS Suppliers (
                  SupplierID INTEGER PRIMARY KEY AUTOINCREMENT,
                  Name VARCHAR(200) NOT NULL,
                  ContactPerson VARCHAR(150),
                  PhoneNumber VARCHAR(30),
                  Email VARCHAR(150),
                  Address VARCHAR(255),
                  created_at TEXT DEFAULT (datetime('now'))
                );
                """
            ))
            conn.execute(text(
                """
                CREATE TABLE IF NOT EXISTS Medicine (
                  MedicineID INTEGER PRIMARY KEY AUTOINCREMENT,
                  Name VARCHAR(255) NOT NULL,
                  GenericName VARCHAR(255),
                  Brand VARCHAR(200),
                  DosageForm VARCHAR(100),
                  Strength VARCHAR(50),
                  Manufacturer VARCHAR(200),
                  Price REAL,
                  Category VARCHAR(100),
                  Description TEXT,
                  created_at TEXT DEFAULT (datetime('now'))
                );
                """
            ))
            conn.execute(text(
                """
                CREATE TABLE IF NOT EXISTS Stock (
                  StockID INTEGER PRIMARY KEY AUTOINCREMENT,
                  MedicineID INTEGER NOT NULL,
                  SupplierID INTEGER,
                  BatchNumber VARCHAR(100),
                  QuantityAvailable INTEGER DEFAULT 0,
                  ReorderLevel INTEGER DEFAULT 0,
                  ExpiryDate TEXT,
                  UnitCost REAL,
                  LastRestockedDate TEXT,
                  created_at TEXT DEFAULT (datetime('now')),
                  updated_at TEXT DEFAULT (datetime('now')),
                  FOREIGN KEY(MedicineID) REFERENCES Medicine(MedicineID),
                  FOREIGN KEY(SupplierID) REFERENCES Suppliers(SupplierID)
                );
                """
            ))
            conn.execute(text(
                """
                CREATE TABLE IF NOT EXISTS Sales (
                  SalesID INTEGER PRIMARY KEY AUTOINCREMENT,
                  InvoiceNumber VARCHAR(100) UNIQUE,
                  EmployeeID INTEGER,
                  TotalAmount REAL,
                  PaymentMethod VARCHAR(50) DEFAULT 'cash',
                  CreatedAt TEXT DEFAULT (datetime('now')),
                  FOREIGN KEY(EmployeeID) REFERENCES Users(EmployeeID)
                );
                """
            ))
            conn.execute(text(
                """
                CREATE TABLE IF NOT EXISTS SalesItems (
                  SalesItemID INTEGER PRIMARY KEY AUTOINCREMENT,
                  SalesID INTEGER NOT NULL,
                  MedicineID INTEGER NOT NULL,
                  StockID INTEGER,
                  Quantity INTEGER NOT NULL,
                  UnitPrice REAL NOT NULL,
                  TotalPrice REAL NOT NULL,
                  FOREIGN KEY(SalesID) REFERENCES Sales(SalesID),
                  FOREIGN KEY(MedicineID) REFERENCES Medicine(MedicineID),
                  FOREIGN KEY(StockID) REFERENCES Stock(StockID)
                );
                """
            ))
            conn.execute(text(
                """
                CREATE TABLE IF NOT EXISTS SeasonalData (
                  SeasonalDataID INTEGER PRIMARY KEY AUTOINCREMENT,
                  MedicineID INTEGER NOT NULL,
                  Month INTEGER NOT NULL,
                  Season VARCHAR(50) NOT NULL,
                  TotalQuantity INTEGER DEFAULT 0,
                  TotalRevenue REAL DEFAULT 0,
                  Year INTEGER NOT NULL,
                  created_at TEXT DEFAULT (datetime('now')),
                  FOREIGN KEY(MedicineID) REFERENCES Medicine(MedicineID)
                );
                """
            ))



