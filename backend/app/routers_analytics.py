from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
import pandas as pd
from datetime import datetime, timedelta

from .database import get_db
from .auth import require_roles

router = APIRouter(prefix="/api/analytics", tags=["analytics"])

@router.get("/pareto")
def get_pareto_analysis(
    days: int = Query(30, description="Number of days to analyze"),
    limit: int = Query(10, description="Number of top medicines to return"),
    db: Session = Depends(get_db),
    user=Depends(require_roles("admin", "pharmacist"))
):
    """Get Pareto analysis of top-selling medicines"""
    start_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
    
    # Get sales data
    rows = db.execute(text("""
        SELECT m.Name, m.MedicineID, 
               SUM(si.Quantity) as TotalQuantity,
               SUM(si.TotalPrice) as TotalRevenue
        FROM SalesItems si
        JOIN Medicine m ON m.MedicineID = si.MedicineID
        JOIN Sales s ON s.SalesID = si.SalesID
        WHERE s.CreatedAt >= :start_date
        GROUP BY m.MedicineID, m.Name
        ORDER BY TotalRevenue DESC
    """), {"start_date": start_date})
    
    data = [dict(r) for r in rows.mappings().all()]
    
    if not data:
        return {"medicines": [], "total_revenue": 0, "pareto_80_cutoff": 0}
    
    # Calculate cumulative percentages
    total_revenue = sum(item['TotalRevenue'] for item in data)
    cumulative_revenue = 0
    
    for item in data:
        cumulative_revenue += item['TotalRevenue']
        item['cumulative_revenue'] = cumulative_revenue
        item['cumulative_percentage'] = (cumulative_revenue / total_revenue) * 100
    
    # Find 80% cutoff
    pareto_80_cutoff = 0
    for item in data:
        if item['cumulative_percentage'] <= 80:
            pareto_80_cutoff += 1
    
    return {
        "medicines": data[:limit],
        "total_revenue": total_revenue,
        "pareto_80_cutoff": pareto_80_cutoff,
        "analysis_period_days": days
    }

@router.get("/daily-sales")
def get_daily_sales_aggregation(
    days: int = Query(30, description="Number of days to analyze"),
    db: Session = Depends(get_db),
    user=Depends(require_roles("admin", "pharmacist"))
):
    """Get daily sales aggregation for time-series analysis"""
    start_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
    
    rows = db.execute(text("""
        SELECT DATE(s.CreatedAt) as sale_date,
               COUNT(DISTINCT s.SalesID) as total_transactions,
               SUM(s.TotalAmount) as total_revenue,
               SUM(si.Quantity) as total_quantity
        FROM Sales s
        JOIN SalesItems si ON si.SalesID = s.SalesID
        WHERE s.CreatedAt >= :start_date
        GROUP BY DATE(s.CreatedAt)
        ORDER BY sale_date
    """), {"start_date": start_date})
    
    return [dict(r) for r in rows.mappings().all()]

@router.get("/medicine-performance")
def get_medicine_performance(
    medicine_id: int = Query(None, description="Specific medicine ID (optional)"),
    days: int = Query(30, description="Number of days to analyze"),
    db: Session = Depends(get_db),
    user=Depends(require_roles("admin", "pharmacist"))
):
    """Get performance metrics for medicines"""
    start_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
    
    where_clause = "WHERE s.CreatedAt >= :start_date"
    params = {"start_date": start_date}
    
    if medicine_id:
        where_clause += " AND m.MedicineID = :medicine_id"
        params["medicine_id"] = medicine_id
    
    rows = db.execute(text(f"""
        SELECT m.MedicineID, m.Name,
               COUNT(DISTINCT s.SalesID) as transaction_count,
               SUM(si.Quantity) as total_quantity_sold,
               SUM(si.TotalPrice) as total_revenue,
               AVG(si.UnitPrice) as avg_unit_price,
               MAX(s.CreatedAt) as last_sale_date
        FROM Medicine m
        LEFT JOIN SalesItems si ON si.MedicineID = m.MedicineID
        LEFT JOIN Sales s ON s.SalesID = si.SalesID
        {where_clause}
        GROUP BY m.MedicineID, m.Name
        ORDER BY total_revenue DESC
    """), params)
    
    return [dict(r) for r in rows.mappings().all()]

@router.get("/summary")
def get_analytics_summary(
    days: int = Query(30, description="Number of days to analyze"),
    db: Session = Depends(get_db),
    user=Depends(require_roles("admin", "pharmacist"))
):
    """Get overall analytics summary"""
    start_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
    
    # Overall metrics
    summary_rows = db.execute(text("""
        SELECT 
            COUNT(DISTINCT s.SalesID) as total_transactions,
            SUM(s.TotalAmount) as total_revenue,
            AVG(s.TotalAmount) as avg_transaction_value,
            COUNT(DISTINCT si.MedicineID) as unique_medicines_sold,
            SUM(si.Quantity) as total_units_sold
        FROM Sales s
        JOIN SalesItems si ON si.SalesID = s.SalesID
        WHERE s.CreatedAt >= :start_date
    """), {"start_date": start_date})
    
    summary = dict(summary_rows.mappings().first())
    
    # Top 5 medicines
    top_medicines = get_pareto_analysis(days, 5, db, user)
    
    # Recent alerts
    from .routers_alerts import get_all_alerts
    alerts = get_all_alerts(30, 10, db, user)
    
    return {
        "summary": summary,
        "top_medicines": top_medicines["medicines"],
        "alerts": alerts,
        "analysis_period_days": days
    }
