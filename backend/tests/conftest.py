import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from sqlalchemy import text

from app.main import app
from app.database import get_db, Base
from app.auth import create_access_token

# Test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

def create_test_tables():
    """Create test tables using the same schema as the main app"""
    with engine.begin() as conn:
        # Create Users table
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS Users (
                UserID INTEGER PRIMARY KEY AUTOINCREMENT,
                Username VARCHAR(50) UNIQUE NOT NULL,
                PasswordHash VARCHAR(255) NOT NULL,
                Role VARCHAR(20) NOT NULL DEFAULT 'pharmacist',
                is_active BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """))
        
        # Create Medicine table
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS Medicine (
                MedicineID INTEGER PRIMARY KEY AUTOINCREMENT,
                Name VARCHAR(200) NOT NULL,
                GenericName VARCHAR(200),
                Brand VARCHAR(100),
                Price DECIMAL(10,2) NOT NULL,
                Description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """))
        
        # Create Suppliers table
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS Suppliers (
                SupplierID INTEGER PRIMARY KEY AUTOINCREMENT,
                Name VARCHAR(200) NOT NULL,
                ContactPerson VARCHAR(100),
                PhoneNumber VARCHAR(30),
                Email VARCHAR(150),
                Address TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """))
        
        # Create Stock table
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS Stock (
                StockID INTEGER PRIMARY KEY AUTOINCREMENT,
                MedicineID INTEGER NOT NULL,
                SupplierID INTEGER NOT NULL,
                BatchNumber VARCHAR(50) NOT NULL,
                QuantityAvailable INTEGER NOT NULL DEFAULT 0,
                ReorderLevel INTEGER NOT NULL DEFAULT 10,
                ExpiryDate DATE,
                UnitCost DECIMAL(10,2),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (MedicineID) REFERENCES Medicine(MedicineID),
                FOREIGN KEY (SupplierID) REFERENCES Suppliers(SupplierID)
            )
        """))
        
        # Create Sales table
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS Sales (
                SalesID INTEGER PRIMARY KEY AUTOINCREMENT,
                InvoiceNumber VARCHAR(50) UNIQUE NOT NULL,
                TotalAmount DECIMAL(10,2) NOT NULL,
                PaymentMethod VARCHAR(20) DEFAULT 'cash',
                CreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """))
        
        # Create SalesItems table
        conn.execute(text("""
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
        """))
        
        # Insert test admin user
        conn.execute(text("""
            INSERT OR IGNORE INTO Users (Username, PasswordHash, Role, is_active)
            VALUES ('admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/HS.s8i2', 'admin', 1)
        """))

@pytest.fixture
def client():
    # Create tables
    create_test_tables()
    
    with TestClient(app) as c:
        yield c
    
    # Clean up
    with engine.begin() as conn:
        conn.execute(text("DROP TABLE IF EXISTS SalesItems"))
        conn.execute(text("DROP TABLE IF EXISTS Sales"))
        conn.execute(text("DROP TABLE IF EXISTS Stock"))
        conn.execute(text("DROP TABLE IF EXISTS Suppliers"))
        conn.execute(text("DROP TABLE IF EXISTS Medicine"))
        conn.execute(text("DROP TABLE IF EXISTS Users"))

@pytest.fixture
def auth_headers():
    token = create_access_token({"sub": "testuser", "role": "admin"})
    return {"Authorization": f"Bearer {token}"}

@pytest.fixture
def sample_medicine():
    return {
        "Name": "Test Medicine",
        "GenericName": "Test Generic",
        "Brand": "Test Brand",
        "Price": 10.50,
        "Description": "Test description"
    }

@pytest.fixture
def sample_supplier():
    return {
        "Name": "Test Supplier",
        "ContactPerson": "John Doe",
        "PhoneNumber": "+1234567890",
        "Email": "test@supplier.com"
    }
