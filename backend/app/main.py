from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.responses import RedirectResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from .database import get_db, ensure_minimal_schema, SessionLocal
from sqlalchemy import text
from .routers_auth import router as auth_router
from .routers_core import router as core_router
from .routers_alerts import router as alerts_router
from .routers_analytics import router as analytics_router
from .routers_sixsigma import router as sixsigma_router
from .routers_forecasting import router as forecasting_router
from .auth import hash_password


app = FastAPI(title="Medical API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/")
def root():
    return RedirectResponse(url="/docs")


@app.get("/api/Medical")
def get_pharmacy(db: Session = Depends(get_db)):
    # Placeholder until models are defined
    return {"message": "Medical info placeholder"}


app.include_router(auth_router)
app.include_router(core_router)
app.include_router(alerts_router)
app.include_router(analytics_router)
app.include_router(sixsigma_router)
app.include_router(forecasting_router)


@app.on_event("startup")
def startup_seed():
    # Ensure minimal schema for SQLite and seed default admin
    ensure_minimal_schema()
    db = SessionLocal()
    try:
        user = db.execute(text("SELECT Username FROM Users WHERE Username=:u"), {"u": "admin"}).first()
        if not user:
            db.execute(
                text("INSERT INTO Users (Username, PasswordHash, FirstName, LastName, Role, is_active) VALUES (:u, :p, :f, :l, :r, 1)"),
                {"u": "admin", "p": hash_password("Admin@123"), "f": "System", "l": "Admin", "r": "admin"},
            )
            
            # Add sample data for demo
            db.execute(text("INSERT INTO Suppliers (Name, ContactPerson, PhoneNumber, Email, Address) VALUES ('MedSupply Co', 'Jan Deo', '+1-555-0123', 'john@medsupply.com', '123 Medical St, City')"))
            db.execute(text("INSERT INTO Suppliers (Name, ContactPerson, PhoneNumber, Email, Address) VALUES ('PharmaCorp', 'Jane Smith', '+1-555-0456', 'jane@pharmacorp.com', '456 Health Ave, Town')"))
            
            # Add comprehensive medicine data
            medicines = [
                ('Paracetamol 500mg', 'Paracetamol', 'Generic', 'Tablet', '500mg', 'Generic Pharma', 2.50, 'Pain Relief', 'Pain and fever relief'),
                ('Amoxicillin 250mg', 'Amoxicillin', 'Generic', 'Capsule', '250mg', 'Generic Pharma', 5.00, 'Antibiotic', 'Bacterial infection treatment'),
                ('Cough Syrup 100ml', 'Dextromethorphan', 'CoughAway', 'Syrup', '100ml', 'CoughAway Inc', 45.00, 'Cough Relief', 'Dry cough suppressant'),
                ('Vitamin D3 1000IU', 'Cholecalciferol', 'VitDMax', 'Tablet', '1000IU', 'Vitamin Corp', 15.00, 'Vitamin', 'Bone health and immunity'),
                ('Omeprazole 20mg', 'Omeprazole', 'AcidGuard', 'Capsule', '20mg', 'Digestive Health', 8.50, 'Digestive', 'Acid reflux treatment'),
                ('Cetirizine 10mg', 'Cetirizine', 'AllerClear', 'Tablet', '10mg', 'Allergy Solutions', 3.75, 'Antihistamine', 'Allergy relief'),
                ('Metformin 500mg', 'Metformin', 'DiabCare', 'Tablet', '500mg', 'Diabetes Care', 4.25, 'Diabetes', 'Type 2 diabetes management'),
                ('Atorvastatin 20mg', 'Atorvastatin', 'CholestGuard', 'Tablet', '20mg', 'Cardio Health', 12.00, 'Cardiovascular', 'Cholesterol management'),
                ('Ibuprofen 400mg', 'Ibuprofen', 'PainRelief', 'Tablet', '400mg', 'Pain Solutions', 6.50, 'Pain Relief', 'Anti-inflammatory pain relief'),
                ('Loratadine 10mg', 'Loratadine', 'AllerFree', 'Tablet', '10mg', 'Allergy Care', 4.00, 'Antihistamine', 'Non-drowsy allergy relief')
            ]
            
            for med in medicines:
                db.execute(text("INSERT INTO Medicine (Name, GenericName, Brand, DosageForm, Strength, Manufacturer, Price, Category, Description) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)"), med)
            
            # Add sample stock
            stock_data = [
                (1, 1, 'P500-A', 100, 20, '2025-12-31', 1.20),
                (2, 1, 'AMX250-B', 50, 10, '2025-06-30', 3.20),
                (3, 1, 'CS100-C', 25, 5, '2025-03-15', 30.00),
                (4, 2, 'VD3-1000', 80, 15, '2026-01-31', 8.50),
                (5, 2, 'OMZ-20', 60, 12, '2025-08-15', 4.25),
                (6, 1, 'CTZ-10', 120, 25, '2025-11-20', 1.80),
                (7, 2, 'MET-500', 90, 18, '2025-09-10', 2.10),
                (8, 1, 'ATV-20', 40, 8, '2025-07-25', 6.00),
                (9, 2, 'IBU-400', 75, 15, '2025-10-30', 3.25),
                (10, 1, 'LOR-10', 110, 22, '2025-12-05', 2.00)
            ]
            
            for stock in stock_data:
                db.execute(text("INSERT INTO Stock (MedicineID, SupplierID, BatchNumber, QuantityAvailable, ReorderLevel, ExpiryDate, UnitCost) VALUES (?, ?, ?, ?, ?, ?, ?)"), stock)
            
            # Add sample sales for analytics
            from datetime import datetime, timedelta
            import random
            
            for i in range(30):  # Last 30 days
                sale_date = datetime.now() - timedelta(days=i)
                db.execute(text("INSERT INTO Sales (InvoiceNumber, TotalAmount, CreatedAt) VALUES (:inv, :total, :date)"),
                          {"inv": f"INV-{i+1:04d}", "total": random.uniform(10, 100), "date": sale_date.strftime('%Y-%m-%d %H:%M:%S')})
                sale_id = db.execute(text("SELECT last_insert_rowid()")).scalar()
                
                # Add random sales items
                med_id = random.randint(1, 3)
                qty = random.randint(1, 5)
                unit_price = random.uniform(2, 50)
                total_price = qty * unit_price
                
                db.execute(text("INSERT INTO SalesItems (SalesID, MedicineID, StockID, Quantity, UnitPrice, TotalPrice) VALUES (:sid, :mid, 1, :qty, :up, :tp)"),
                          {"sid": sale_id, "mid": med_id, "qty": qty, "up": unit_price, "tp": total_price})
            
            db.commit()
    finally:
        db.close()


