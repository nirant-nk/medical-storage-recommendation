from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text

from .database import get_db
from .auth import require_roles


router = APIRouter(prefix="/api", tags=["core"])


# Medicines
@router.get("/medicines")
def list_medicines(db: Session = Depends(get_db)):
    rows = db.execute(text("SELECT * FROM Medicine ORDER BY Name"))
    return [dict(r) for r in rows.mappings().all()]


@router.post("/medicines")
def add_medicine(payload: dict, db: Session = Depends(get_db), user=Depends(require_roles("admin", "pharmacist"))):
    name = payload.get("Name")
    if not name:
        raise HTTPException(status_code=400, detail="Name required")
    db.execute(text("INSERT INTO Medicine (Name, GenericName, Brand, Price) VALUES (:n, :g, :b, :p)"),
               {"n": name, "g": payload.get("GenericName"), "b": payload.get("Brand"), "p": payload.get("Price")})
    db.commit()
    return {"message": "created"}


# Suppliers
@router.get("/suppliers")
def list_suppliers(db: Session = Depends(get_db)):
    rows = db.execute(text("SELECT * FROM Suppliers ORDER BY Name"))
    return [dict(r) for r in rows.mappings().all()]


@router.post("/suppliers")
def add_supplier(payload: dict, db: Session = Depends(get_db), user=Depends(require_roles("admin", "pharmacist"))):
    name = payload.get("Name")
    if not name:
        raise HTTPException(status_code=400, detail="Name required")
    db.execute(text("INSERT INTO Suppliers (Name, ContactPerson, PhoneNumber, Email) VALUES (:n, :c, :p, :e)"),
               {"n": name, "c": payload.get("ContactPerson"), "p": payload.get("PhoneNumber"), "e": payload.get("Email")})
    db.commit()
    return {"message": "created"}


# Stock
@router.get("/stock")
def list_stock(db: Session = Depends(get_db)):
    rows = db.execute(text("""
        SELECT s.*, m.Name as MedicineName FROM Stock s
        JOIN Medicine m ON m.MedicineID = s.MedicineID
        ORDER BY m.Name
    """))
    return [dict(r) for r in rows.mappings().all()]


@router.post("/stock/restock")
def restock(payload: dict, db: Session = Depends(get_db), user=Depends(require_roles("admin", "pharmacist"))):
    required = ["MedicineID", "Quantity", "UnitCost"]
    if any(k not in payload for k in required):
        raise HTTPException(status_code=400, detail="MedicineID, Quantity, UnitCost required")
    db.execute(text(
        "INSERT INTO Stock (MedicineID, SupplierID, BatchNumber, QuantityAvailable, ReorderLevel, ExpiryDate, UnitCost)"
        " VALUES (:mid, :sid, :bn, :qty, :rl, :exp, :uc)"),
        {"mid": payload["MedicineID"], "sid": payload.get("SupplierID"), "bn": payload.get("BatchNumber"),
         "qty": payload["Quantity"], "rl": payload.get("ReorderLevel", 0), "exp": payload.get("ExpiryDate"),
         "uc": payload["UnitCost"]}
    )
    db.commit()
    return {"message": "restocked"}


# Sales (atomic)
@router.post("/sales")
def create_sale(payload: dict, db: Session = Depends(get_db), user=Depends(require_roles("admin", "pharmacist", "cashier"))):
    items = payload.get("items", [])
    if not items:
        raise HTTPException(status_code=400, detail="items required")
    # Begin transaction
    try:
        total = 0.0
        for it in items:
            qty = int(it.get("Quantity", 0))
            if qty <= 0:
                raise HTTPException(status_code=400, detail="invalid quantity")
        
        # Generate invoice number
        invoice_num = payload.get("invoice", f"INV-{int(__import__('time').time())}")
        
        res = db.execute(text("INSERT INTO Sales (InvoiceNumber, EmployeeID, TotalAmount, PaymentMethod) VALUES (:inv, :eid, :tot, :pm)"),
                         {"inv": invoice_num, "eid": 1, "tot": 0, "pm": payload.get("payment_method", "cash")})
        sales_id = res.lastrowid
        for it in items:
            # validate stock
            sid = it.get("StockID")
            row = db.execute(text("SELECT QuantityAvailable, UnitCost FROM Stock WHERE StockID=:sid"), {"sid": sid}).mappings().first()
            if not row or row["QuantityAvailable"] < it["Quantity"]:
                raise HTTPException(status_code=400, detail=f"Insufficient stock for StockID {sid}")
            unit_price = float(it.get("UnitPrice", row.get("UnitCost", 0)))
            line_total = unit_price * it["Quantity"]
            total += line_total
            db.execute(text("UPDATE Stock SET QuantityAvailable = QuantityAvailable - :q WHERE StockID=:sid"), {"q": it["Quantity"], "sid": sid})
            db.execute(text("INSERT INTO SalesItems (SalesID, MedicineID, StockID, Quantity, UnitPrice, TotalPrice) VALUES (:sid, :mid, :st, :q, :up, :tp)"),
                       {"sid": sales_id, "mid": it["MedicineID"], "st": sid, "q": it["Quantity"], "up": unit_price, "tp": line_total})
        db.execute(text("UPDATE Sales SET TotalAmount=:t WHERE SalesID=:sid"), {"t": total, "sid": sales_id})
        db.commit()
        return {"SalesID": sales_id, "TotalAmount": total, "InvoiceNumber": invoice_num}
    except Exception:
        db.rollback()
        raise


# Get sales history
@router.get("/sales")
def get_sales(db: Session = Depends(get_db), user=Depends(require_roles("admin", "pharmacist", "cashier"))):
    rows = db.execute(text("""
        SELECT s.*, u.FirstName, u.LastName FROM Sales s
        LEFT JOIN Users u ON u.EmployeeID = s.EmployeeID
        ORDER BY s.CreatedAt DESC
        LIMIT 100
    """))
    return [dict(r) for r in rows.mappings().all()]


# Get sales items for a specific sale
@router.get("/sales/{sales_id}/items")
def get_sales_items(sales_id: int, db: Session = Depends(get_db), user=Depends(require_roles("admin", "pharmacist", "cashier"))):
    rows = db.execute(text("""
        SELECT si.*, m.Name as MedicineName FROM SalesItems si
        JOIN Medicine m ON m.MedicineID = si.MedicineID
        WHERE si.SalesID = :sid
    """), {"sid": sales_id})
    return [dict(r) for r in rows.mappings().all()]


# Update medicine
@router.put("/medicines/{medicine_id}")
def update_medicine(medicine_id: int, payload: dict, db: Session = Depends(get_db), user=Depends(require_roles("admin", "pharmacist"))):
    db.execute(text("""
        UPDATE Medicine SET 
        Name = :name, GenericName = :generic, Brand = :brand, 
        DosageForm = :dosage, Strength = :strength, Manufacturer = :manufacturer,
        Price = :price, Category = :category, Description = :description
        WHERE MedicineID = :mid
    """), {
        "mid": medicine_id,
        "name": payload.get("Name"),
        "generic": payload.get("GenericName"),
        "brand": payload.get("Brand"),
        "dosage": payload.get("DosageForm"),
        "strength": payload.get("Strength"),
        "manufacturer": payload.get("Manufacturer"),
        "price": payload.get("Price"),
        "category": payload.get("Category"),
        "description": payload.get("Description")
    })
    db.commit()
    return {"message": "updated"}


# Delete medicine
@router.delete("/medicines/{medicine_id}")
def delete_medicine(medicine_id: int, db: Session = Depends(get_db), user=Depends(require_roles("admin"))):
    # Check if medicine has stock or sales
    stock_count = db.execute(text("SELECT COUNT(*) as count FROM Stock WHERE MedicineID = :mid"), {"mid": medicine_id}).scalar()
    sales_count = db.execute(text("SELECT COUNT(*) as count FROM SalesItems WHERE MedicineID = :mid"), {"mid": medicine_id}).scalar()
    
    if stock_count > 0 or sales_count > 0:
        raise HTTPException(status_code=400, detail="Cannot delete medicine with existing stock or sales records")
    
    db.execute(text("DELETE FROM Medicine WHERE MedicineID = :mid"), {"mid": medicine_id})
    db.commit()
    return {"message": "deleted"}


# Update stock
@router.put("/stock/{stock_id}")
def update_stock(stock_id: int, payload: dict, db: Session = Depends(get_db), user=Depends(require_roles("admin", "pharmacist"))):
    db.execute(text("""
        UPDATE Stock SET 
        QuantityAvailable = :qty, ReorderLevel = :reorder, 
        ExpiryDate = :expiry, UnitCost = :cost, updated_at = datetime('now')
        WHERE StockID = :sid
    """), {
        "sid": stock_id,
        "qty": payload.get("QuantityAvailable"),
        "reorder": payload.get("ReorderLevel"),
        "expiry": payload.get("ExpiryDate"),
        "cost": payload.get("UnitCost")
    })
    db.commit()
    return {"message": "updated"}


# Get dashboard analytics
@router.get("/dashboard/analytics")
def get_dashboard_analytics(db: Session = Depends(get_db), user=Depends(require_roles("admin", "pharmacist", "cashier"))):
    # Total sales today
    today_sales = db.execute(text("""
        SELECT COALESCE(SUM(TotalAmount), 0) as total FROM Sales 
        WHERE DATE(CreatedAt) = DATE('now')
    """)).scalar()
    
    # Total medicines in stock
    total_medicines = db.execute(text("SELECT COUNT(DISTINCT MedicineID) as count FROM Stock WHERE QuantityAvailable > 0")).scalar()
    
    # Low stock medicines
    low_stock = db.execute(text("""
        SELECT COUNT(*) as count FROM Stock s
        JOIN Medicine m ON m.MedicineID = s.MedicineID
        WHERE s.QuantityAvailable <= s.ReorderLevel
    """)).scalar()
    
    # Recent sales with medicine names
    recent_sales = db.execute(text("""
        SELECT DISTINCT s.SalesID, s.InvoiceNumber, s.TotalAmount, s.CreatedAt, s.PaymentMethod,
               GROUP_CONCAT(m.Name, ', ') as MedicineNames,
               COUNT(si.SalesItemID) as ItemCount
        FROM Sales s
        JOIN SalesItems si ON s.SalesID = si.SalesID
        JOIN Medicine m ON si.MedicineID = m.MedicineID
        GROUP BY s.SalesID, s.InvoiceNumber, s.TotalAmount, s.CreatedAt, s.PaymentMethod
        ORDER BY s.CreatedAt DESC LIMIT 5
    """)).mappings().all()
    
    return {
        "today_sales": today_sales,
        "total_medicines": total_medicines,
        "low_stock_count": low_stock,
        "recent_sales": [dict(r) for r in recent_sales]
    }


# Get seasonal analytics
@router.get("/analytics/seasonal")
def get_seasonal_analytics(db: Session = Depends(get_db), user=Depends(require_roles("admin", "pharmacist"))):
    # First try to get data from SeasonalData table (uploaded CSV data)
    seasonal_data = db.execute(text("""
        SELECT 
            m.Name as MedicineName,
            m.Category,
            sd.Month,
            sd.Year,
            sd.TotalQuantity,
            sd.TotalRevenue,
            sd.Season
        FROM SeasonalData sd
        JOIN Medicine m ON m.MedicineID = sd.MedicineID
        ORDER BY sd.Year, sd.Month, m.Name
    """)).mappings().all()
    
    # If no CSV data, get from actual sales
    if not seasonal_data:
        seasonal_data = db.execute(text("""
            SELECT 
                m.Name as MedicineName,
                m.Category,
                strftime('%m', s.CreatedAt) as Month,
                strftime('%Y', s.CreatedAt) as Year,
                SUM(si.Quantity) as TotalQuantity,
                SUM(si.TotalPrice) as TotalRevenue,
                CASE 
                    WHEN strftime('%m', s.CreatedAt) IN ('12', '01', '02') THEN 'Winter'
                    WHEN strftime('%m', s.CreatedAt) IN ('03', '04', '05') THEN 'Spring'
                    WHEN strftime('%m', s.CreatedAt) IN ('06', '07', '08') THEN 'Summer'
                    ELSE 'Monsoon'
                END as Season
            FROM SalesItems si
            JOIN Medicine m ON m.MedicineID = si.MedicineID
            JOIN Sales s ON s.SalesID = si.SalesID
            WHERE s.CreatedAt >= datetime('now', '-1 year')
            GROUP BY m.MedicineID, strftime('%m', s.CreatedAt), strftime('%Y', s.CreatedAt)
            ORDER BY m.Name, Month
        """)).mappings().all()
    
    return [dict(r) for r in seasonal_data]


# Upload CSV data
@router.post("/analytics/upload-csv")
def upload_csv_data(csv_data: dict, db: Session = Depends(get_db), user=Depends(require_roles("admin"))):
    try:
        data = csv_data.get("data", [])
        if not data:
            raise HTTPException(status_code=400, detail="No data provided")
        
        # Clear existing seasonal data
        db.execute(text("DELETE FROM SeasonalData"))
        
        processed_count = 0
        for row in data:
            # Get or create medicine
            medicine_name = row.get("MedicineName", "")
            category = row.get("Category", "Unknown")
            
            # Find medicine by name
            medicine = db.execute(text("SELECT MedicineID FROM Medicine WHERE Name = :name"), 
                                {"name": medicine_name}).fetchone()
            
            if not medicine:
                # Create medicine if it doesn't exist
                result = db.execute(text("""
                    INSERT INTO Medicine (Name, Category, Price, created_at)
                    VALUES (:name, :category, 0, datetime('now'))
                """), {"name": medicine_name, "category": category})
                medicine_id = result.lastrowid
            else:
                medicine_id = medicine[0]
            
            # Clean price values (remove ₹ symbol)
            unit_price = str(row.get("UnitPrice", 0)).replace("₹", "").replace(",", "")
            total_price = str(row.get("TotalPrice", 0)).replace("₹", "").replace(",", "")
            
            # Insert into SeasonalData table
            db.execute(text("""
                INSERT INTO SeasonalData (MedicineID, Month, Season, TotalQuantity, TotalRevenue, Year, created_at)
                VALUES (:medicine_id, :month, :season, :quantity, :revenue, :year, datetime('now'))
            """), {
                "medicine_id": medicine_id,
                "month": int(row.get("Month", 1)),
                "season": row.get("Season", "Unknown"),
                "quantity": int(row.get("Quantity", 0)),
                "revenue": float(total_price),
                "year": int(row.get("Year", 2024))
            })
            processed_count += 1
        
        db.commit()
        return {"message": "CSV data uploaded successfully", "records_processed": processed_count}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error processing CSV data: {str(e)}")


# Get comprehensive analytics for reports
@router.get("/analytics/reports")
def get_analytics_reports(db: Session = Depends(get_db), user=Depends(require_roles("admin", "pharmacist"))):
    try:
        # Top selling medicines
        top_medicines = db.execute(text("""
            SELECT 
                m.Name as MedicineName,
                m.Category,
                SUM(si.Quantity) as TotalQuantity,
                SUM(si.TotalPrice) as TotalRevenue,
                COUNT(DISTINCT s.SalesID) as SaleCount
            FROM SalesItems si
            JOIN Medicine m ON m.MedicineID = si.MedicineID
            JOIN Sales s ON s.SalesID = si.SalesID
            WHERE s.CreatedAt >= datetime('now', '-1 year')
            GROUP BY m.MedicineID, m.Name, m.Category
            ORDER BY TotalQuantity DESC
            LIMIT 10
        """)).mappings().all()
        
        # Monthly sales trend
        monthly_trend = db.execute(text("""
            SELECT 
                strftime('%Y-%m', s.CreatedAt) as Month,
                COUNT(DISTINCT s.SalesID) as SaleCount,
                SUM(s.TotalAmount) as TotalRevenue,
                SUM(si.Quantity) as TotalQuantity
            FROM Sales s
            JOIN SalesItems si ON s.SalesID = si.SalesID
            WHERE s.CreatedAt >= datetime('now', '-1 year')
            GROUP BY strftime('%Y-%m', s.CreatedAt)
            ORDER BY Month
        """)).mappings().all()
        
        # Category performance
        category_performance = db.execute(text("""
            SELECT 
                m.Category,
                COUNT(DISTINCT s.SalesID) as SaleCount,
                SUM(s.TotalAmount) as TotalRevenue,
                SUM(si.Quantity) as TotalQuantity
            FROM Sales s
            JOIN SalesItems si ON s.SalesID = si.SalesID
            JOIN Medicine m ON m.MedicineID = si.MedicineID
            WHERE s.CreatedAt >= datetime('now', '-1 year')
            GROUP BY m.Category
            ORDER BY TotalRevenue DESC
        """)).mappings().all()
        
        # Low stock medicines
        low_stock = db.execute(text("""
            SELECT 
                m.Name as MedicineName,
                m.Category,
                s.QuantityAvailable,
                s.ReorderLevel,
                s.ExpiryDate
            FROM Stock s
            JOIN Medicine m ON m.MedicineID = s.MedicineID
            WHERE s.QuantityAvailable <= s.ReorderLevel
            ORDER BY s.QuantityAvailable ASC
        """)).mappings().all()
        
        return {
            "top_medicines": [dict(r) for r in top_medicines],
            "monthly_trend": [dict(r) for r in monthly_trend],
            "category_performance": [dict(r) for r in category_performance],
            "low_stock": [dict(r) for r in low_stock]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating analytics: {str(e)}")


