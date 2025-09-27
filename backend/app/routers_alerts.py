from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from datetime import datetime, timedelta

from .database import get_db
from .auth import require_roles

router = APIRouter(prefix="/api/alerts", tags=["alerts"])

@router.get("/reorder")
def get_reorder_alerts(db: Session = Depends(get_db), user=Depends(require_roles("admin", "pharmacist"))):
    """Get medicines that need reordering (stock <= reorder level)"""
    rows = db.execute(text("""
        SELECT s.*, m.Name as MedicineName, m.Price
        FROM Stock s
        JOIN Medicine m ON m.MedicineID = s.MedicineID
        WHERE s.QuantityAvailable <= s.ReorderLevel
        ORDER BY s.QuantityAvailable ASC
    """))
    return [dict(r) for r in rows.mappings().all()]

@router.get("/expiry")
def get_expiry_alerts(days: int = 30, db: Session = Depends(get_db), user=Depends(require_roles("admin", "pharmacist"))):
    """Get medicines expiring within specified days"""
    cutoff_date = (datetime.now() + timedelta(days=days)).strftime('%Y-%m-%d')
    rows = db.execute(text("""
        SELECT s.*, m.Name as MedicineName, m.Price,
               julianday(s.ExpiryDate) - julianday('now') as DaysToExpiry
        FROM Stock s
        JOIN Medicine m ON m.MedicineID = s.MedicineID
        WHERE s.ExpiryDate <= :cutoff AND s.QuantityAvailable > 0
        ORDER BY s.ExpiryDate ASC
    """), {"cutoff": cutoff_date})
    return [dict(r) for r in rows.mappings().all()]

@router.get("/low-stock")
def get_low_stock_alerts(threshold: int = 10, db: Session = Depends(get_db), user=Depends(require_roles("admin", "pharmacist"))):
    """Get medicines with low stock (below threshold)"""
    rows = db.execute(text("""
        SELECT s.*, m.Name as MedicineName, m.Price
        FROM Stock s
        JOIN Medicine m ON m.MedicineID = s.MedicineID
        WHERE s.QuantityAvailable < :threshold
        ORDER BY s.QuantityAvailable ASC
    """), {"threshold": threshold})
    return [dict(r) for r in rows.mappings().all()]

@router.get("/all")
def get_all_alerts(days: int = 30, threshold: int = 10, db: Session = Depends(get_db), user=Depends(require_roles("admin", "pharmacist"))):
    """Get all types of alerts combined"""
    reorder = get_reorder_alerts(db, user)
    expiry = get_expiry_alerts(days, db, user)
    low_stock = get_low_stock_alerts(threshold, db, user)
    
    return {
        "reorder_alerts": reorder,
        "expiry_alerts": expiry,
        "low_stock_alerts": low_stock,
        "total_alerts": len(reorder) + len(expiry) + len(low_stock)
    }
