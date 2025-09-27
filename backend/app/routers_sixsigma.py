from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response
from sqlalchemy.orm import Session
from sqlalchemy import text
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import io
import base64
from datetime import datetime, timedelta
from scipy import stats

from .database import get_db
from .auth import require_roles

router = APIRouter(prefix="/api/sixsigma", tags=["sixsigma"])

@router.get("/control-chart")
def get_control_chart(
    medicine_id: int = Query(..., description="Medicine ID to analyze"),
    days: int = Query(30, description="Number of days to analyze"),
    db: Session = Depends(get_db),
    user=Depends(require_roles("admin", "pharmacist"))
):
    """Generate control chart for medicine demand"""
    start_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
    
    # Get daily sales data
    rows = db.execute(text("""
        SELECT DATE(s.CreatedAt) as sale_date,
               SUM(si.Quantity) as daily_quantity
        FROM Sales s
        JOIN SalesItems si ON si.SalesID = s.SalesID
        WHERE si.MedicineID = :medicine_id 
          AND s.CreatedAt >= :start_date
        GROUP BY DATE(s.CreatedAt)
        ORDER BY sale_date
    """), {"medicine_id": medicine_id, "start_date": start_date})
    
    data = [dict(r) for r in rows.mappings().all()]
    
    if len(data) < 3:
        return {"error": "Insufficient data for control chart analysis"}
    
    # Convert to DataFrame
    df = pd.DataFrame(data)
    df['sale_date'] = pd.to_datetime(df['sale_date'])
    df = df.set_index('sale_date')
    
    # Calculate control limits
    mean_demand = df['daily_quantity'].mean()
    std_demand = df['daily_quantity'].std()
    
    # Control limits (3-sigma)
    ucl = mean_demand + (3 * std_demand)  # Upper Control Limit
    lcl = max(0, mean_demand - (3 * std_demand))  # Lower Control Limit
    
    # Identify out-of-control points
    out_of_control = df[(df['daily_quantity'] > ucl) | (df['daily_quantity'] < lcl)]
    
    # Generate control chart
    plt.figure(figsize=(12, 6))
    plt.plot(df.index, df['daily_quantity'], 'b-o', label='Daily Demand', markersize=4)
    plt.axhline(y=mean_demand, color='g', linestyle='-', label=f'Center Line ({mean_demand:.1f})')
    plt.axhline(y=ucl, color='r', linestyle='--', label=f'UCL ({ucl:.1f})')
    plt.axhline(y=lcl, color='r', linestyle='--', label=f'LCL ({lcl:.1f})')
    
    # Highlight out-of-control points
    if not out_of_control.empty:
        plt.scatter(out_of_control.index, out_of_control['daily_quantity'], 
                   color='red', s=100, zorder=5, label='Out of Control')
    
    plt.title(f'Control Chart - Medicine ID {medicine_id}')
    plt.xlabel('Date')
    plt.ylabel('Daily Quantity Sold')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.xticks(rotation=45)
    plt.tight_layout()
    
    # Convert to base64
    buffer = io.BytesIO()
    plt.savefig(buffer, format='png', dpi=150, bbox_inches='tight')
    buffer.seek(0)
    image_base64 = base64.b64encode(buffer.getvalue()).decode()
    plt.close()
    
    return {
        "chart_image": f"data:image/png;base64,{image_base64}",
        "statistics": {
            "mean_demand": float(mean_demand),
            "std_demand": float(std_demand),
            "upper_control_limit": float(ucl),
            "lower_control_limit": float(lcl),
            "out_of_control_points": len(out_of_control),
            "total_data_points": len(df)
        },
        "out_of_control_dates": out_of_control.index.strftime('%Y-%m-%d').tolist() if not out_of_control.empty else []
    }

@router.get("/histogram")
def get_histogram(
    medicine_id: int = Query(..., description="Medicine ID to analyze"),
    days: int = Query(30, description="Number of days to analyze"),
    bins: int = Query(10, description="Number of histogram bins"),
    db: Session = Depends(get_db),
    user=Depends(require_roles("admin", "pharmacist"))
):
    """Generate histogram for medicine demand distribution"""
    start_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
    
    # Get daily sales data
    rows = db.execute(text("""
        SELECT DATE(s.CreatedAt) as sale_date,
               SUM(si.Quantity) as daily_quantity
        FROM Sales s
        JOIN SalesItems si ON si.SalesID = s.SalesID
        WHERE si.MedicineID = :medicine_id 
          AND s.CreatedAt >= :start_date
        GROUP BY DATE(s.CreatedAt)
        ORDER BY sale_date
    """), {"medicine_id": medicine_id, "start_date": start_date})
    
    data = [dict(r) for r in rows.mappings().all()]
    
    if len(data) < 3:
        return {"error": "Insufficient data for histogram analysis"}
    
    quantities = [d['daily_quantity'] for d in data]
    
    # Generate histogram
    plt.figure(figsize=(10, 6))
    n, bins_edges, patches = plt.hist(quantities, bins=bins, alpha=0.7, color='skyblue', edgecolor='black')
    
    # Add statistics
    mean_val = np.mean(quantities)
    std_val = np.std(quantities)
    median_val = np.median(quantities)
    
    plt.axvline(mean_val, color='red', linestyle='--', linewidth=2, label=f'Mean: {mean_val:.1f}')
    plt.axvline(median_val, color='green', linestyle='--', linewidth=2, label=f'Median: {median_val:.1f}')
    
    plt.title(f'Demand Distribution - Medicine ID {medicine_id}')
    plt.xlabel('Daily Quantity Sold')
    plt.ylabel('Frequency')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    
    # Convert to base64
    buffer = io.BytesIO()
    plt.savefig(buffer, format='png', dpi=150, bbox_inches='tight')
    buffer.seek(0)
    image_base64 = base64.b64encode(buffer.getvalue()).decode()
    plt.close()
    
    # Calculate distribution statistics
    skewness = stats.skew(quantities)
    kurtosis = stats.kurtosis(quantities)
    
    return {
        "chart_image": f"data:image/png;base64,{image_base64}",
        "statistics": {
            "mean": float(mean_val),
            "median": float(median_val),
            "std_dev": float(std_val),
            "min": float(min(quantities)),
            "max": float(max(quantities)),
            "skewness": float(skewness),
            "kurtosis": float(kurtosis),
            "total_data_points": len(quantities)
        },
        "distribution_analysis": {
            "is_normal": bool(abs(skewness) < 0.5 and abs(kurtosis) < 0.5),
            "distribution_type": "Normal" if abs(skewness) < 0.5 else ("Right-skewed" if skewness > 0 else "Left-skewed")
        }
    }

@router.get("/boxplot")
def get_boxplot(
    medicine_id: int = Query(..., description="Medicine ID to analyze"),
    days: int = Query(30, description="Number of days to analyze"),
    db: Session = Depends(get_db),
    user=Depends(require_roles("admin", "pharmacist"))
):
    """Generate boxplot for medicine demand analysis"""
    start_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
    
    # Get daily sales data
    rows = db.execute(text("""
        SELECT DATE(s.CreatedAt) as sale_date,
               SUM(si.Quantity) as daily_quantity
        FROM Sales s
        JOIN SalesItems si ON si.SalesID = s.SalesID
        WHERE si.MedicineID = :medicine_id 
          AND s.CreatedAt >= :start_date
        GROUP BY DATE(s.CreatedAt)
        ORDER BY sale_date
    """), {"medicine_id": medicine_id, "start_date": start_date})
    
    data = [dict(r) for r in rows.mappings().all()]
    
    if len(data) < 3:
        return {"error": "Insufficient data for boxplot analysis"}
    
    quantities = [d['daily_quantity'] for d in data]
    
    # Generate boxplot
    plt.figure(figsize=(8, 6))
    box_plot = plt.boxplot(quantities, patch_artist=True, labels=[f'Medicine {medicine_id}'])
    box_plot['boxes'][0].set_facecolor('lightblue')
    
    plt.title(f'Demand Distribution - Medicine ID {medicine_id}')
    plt.ylabel('Daily Quantity Sold')
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    
    # Convert to base64
    buffer = io.BytesIO()
    plt.savefig(buffer, format='png', dpi=150, bbox_inches='tight')
    buffer.seek(0)
    image_base64 = base64.b64encode(buffer.getvalue()).decode()
    plt.close()
    
    # Calculate boxplot statistics
    q1 = np.percentile(quantities, 25)
    q2 = np.percentile(quantities, 50)  # median
    q3 = np.percentile(quantities, 75)
    iqr = q3 - q1
    
    # Identify outliers
    lower_fence = q1 - 1.5 * iqr
    upper_fence = q3 + 1.5 * iqr
    outliers = [q for q in quantities if q < lower_fence or q > upper_fence]
    
    return {
        "chart_image": f"data:image/png;base64,{image_base64}",
        "statistics": {
            "q1": float(q1),
            "median": float(q2),
            "q3": float(q3),
            "iqr": float(iqr),
            "lower_fence": float(lower_fence),
            "upper_fence": float(upper_fence),
            "outliers": [float(o) for o in outliers],
            "outlier_count": len(outliers)
        }
    }

@router.get("/process-capability")
def get_process_capability(
    medicine_id: int = Query(..., description="Medicine ID to analyze"),
    days: int = Query(30, description="Number of days to analyze"),
    target_demand: float = Query(None, description="Target daily demand (optional)"),
    tolerance: float = Query(None, description="Tolerance range (optional)"),
    db: Session = Depends(get_db),
    user=Depends(require_roles("admin", "pharmacist"))
):
    """Calculate process capability metrics"""
    start_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
    
    # Get daily sales data
    rows = db.execute(text("""
        SELECT DATE(s.CreatedAt) as sale_date,
               SUM(si.Quantity) as daily_quantity
        FROM Sales s
        JOIN SalesItems si ON si.SalesID = s.SalesID
        WHERE si.MedicineID = :medicine_id 
          AND s.CreatedAt >= :start_date
        GROUP BY DATE(s.CreatedAt)
        ORDER BY sale_date
    """), {"medicine_id": medicine_id, "start_date": start_date})
    
    data = [dict(r) for r in rows.mappings().all()]
    
    if len(data) < 3:
        return {"error": "Insufficient data for process capability analysis"}
    
    quantities = [d['daily_quantity'] for d in data]
    mean_demand = np.mean(quantities)
    std_demand = np.std(quantities)
    
    # Use provided target or calculate from data
    if target_demand is None:
        target_demand = mean_demand
    
    # Use provided tolerance or calculate from data
    if tolerance is None:
        tolerance = 3 * std_demand  # 3-sigma tolerance
    
    # Calculate process capability indices
    usl = target_demand + tolerance  # Upper Specification Limit
    lsl = max(0, target_demand - tolerance)  # Lower Specification Limit
    
    cp = (usl - lsl) / (6 * std_demand) if std_demand > 0 else 0
    cpk = min((usl - mean_demand) / (3 * std_demand), 
              (mean_demand - lsl) / (3 * std_demand)) if std_demand > 0 else 0
    
    # Process capability assessment
    if cp >= 1.33 and cpk >= 1.33:
        capability = "Excellent"
    elif cp >= 1.0 and cpk >= 1.0:
        capability = "Capable"
    elif cp >= 0.67 and cpk >= 0.67:
        capability = "Marginal"
    else:
        capability = "Incapable"
    
    return {
        "process_metrics": {
            "mean_demand": float(mean_demand),
            "std_demand": float(std_demand),
            "target_demand": float(target_demand),
            "tolerance": float(tolerance),
            "usl": float(usl),
            "lsl": float(lsl)
        },
        "capability_indices": {
            "cp": float(cp),
            "cpk": float(cpk)
        },
        "capability_assessment": capability,
        "recommendations": {
            "improve_consistency": bool(std_demand > tolerance / 3),
            "adjust_target": bool(abs(mean_demand - target_demand) > tolerance / 2),
            "reduce_variability": bool(cp < 1.0)
        }
    }
