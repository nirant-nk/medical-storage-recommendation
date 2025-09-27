from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error
import warnings
warnings.filterwarnings('ignore')

from .database import get_db
from .auth import require_roles

router = APIRouter(prefix="/api/forecasting", tags=["forecasting"])

@router.get("/simple-forecast")
def get_simple_forecast(
    medicine_id: int = Query(..., description="Medicine ID to forecast"),
    days: int = Query(30, description="Historical days to analyze"),
    forecast_periods: int = Query(7, description="Number of days to forecast"),
    db: Session = Depends(get_db),
    user=Depends(require_roles("admin", "pharmacist"))
):
    """Simple forecasting using moving average and linear regression"""
    start_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
    
    # Get historical data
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
        return {"error": "Insufficient data for forecasting"}
    
    # Convert to DataFrame
    df = pd.DataFrame(data)
    df['sale_date'] = pd.to_datetime(df['sale_date'])
    df = df.set_index('sale_date')
    
    # Fill missing dates with 0
    date_range = pd.date_range(start=df.index.min(), end=df.index.max(), freq='D')
    df = df.reindex(date_range, fill_value=0)
    
    # Calculate moving averages
    df['ma_3'] = df['daily_quantity'].rolling(window=3, min_periods=1).mean()
    df['ma_7'] = df['daily_quantity'].rolling(window=7, min_periods=1).mean()
    
    # Simple linear regression forecast
    X = np.arange(len(df)).reshape(-1, 1)
    y = df['daily_quantity'].values
    
    model = LinearRegression()
    model.fit(X, y)
    
    # Generate future dates
    last_date = df.index.max()
    future_dates = pd.date_range(start=last_date + timedelta(days=1), 
                                periods=forecast_periods, freq='D')
    
    # Predict future values
    future_X = np.arange(len(df), len(df) + forecast_periods).reshape(-1, 1)
    future_predictions = model.predict(future_X)
    
    # Calculate accuracy metrics on historical data
    historical_predictions = model.predict(X)
    mae = mean_absolute_error(y, historical_predictions)
    mse = mean_squared_error(y, historical_predictions)
    rmse = np.sqrt(mse)
    
    # Calculate trend
    trend = "Increasing" if model.coef_[0] > 0 else "Decreasing" if model.coef_[0] < 0 else "Stable"
    
    return {
        "forecast": [
            {
                "date": date.strftime('%Y-%m-%d'),
                "predicted_quantity": float(pred),
                "confidence_interval_lower": float(max(0, pred - rmse)),
                "confidence_interval_upper": float(pred + rmse)
            }
            for date, pred in zip(future_dates, future_predictions)
        ],
        "model_metrics": {
            "mean_absolute_error": float(mae),
            "root_mean_squared_error": float(rmse),
            "trend": trend,
            "trend_slope": float(model.coef_[0])
        },
        "historical_summary": {
            "mean_daily_demand": float(df['daily_quantity'].mean()),
            "std_daily_demand": float(df['daily_quantity'].std()),
            "total_data_points": len(df)
        }
    }

@router.get("/seasonal-forecast")
def get_seasonal_forecast(
    medicine_id: int = Query(..., description="Medicine ID to forecast"),
    days: int = Query(90, description="Historical days to analyze"),
    forecast_periods: int = Query(7, description="Number of days to forecast"),
    db: Session = Depends(get_db),
    user=Depends(require_roles("admin", "pharmacist"))
):
    """Seasonal forecasting with trend and seasonality detection"""
    start_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
    
    # Get historical data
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
    
    if len(data) < 14:  # Need at least 2 weeks for seasonality
        return {"error": "Insufficient data for seasonal forecasting (need at least 14 days)"}
    
    # Convert to DataFrame
    df = pd.DataFrame(data)
    df['sale_date'] = pd.to_datetime(df['sale_date'])
    df = df.set_index('sale_date')
    
    # Fill missing dates with 0
    date_range = pd.date_range(start=df.index.min(), end=df.index.max(), freq='D')
    df = df.reindex(date_range, fill_value=0)
    
    # Add time features
    df['day_of_week'] = df.index.dayofweek
    df['day_of_month'] = df.index.day
    df['week_of_year'] = df.index.isocalendar().week
    
    # Calculate seasonal patterns
    weekly_pattern = df.groupby('day_of_week')['daily_quantity'].mean()
    
    # Simple seasonal adjustment
    df['seasonal_component'] = df['day_of_week'].map(weekly_pattern)
    df['deseasonalized'] = df['daily_quantity'] - df['seasonal_component']
    
    # Trend analysis
    X = np.arange(len(df)).reshape(-1, 1)
    y = df['deseasonalized'].values
    
    model = LinearRegression()
    model.fit(X, y)
    
    # Generate future dates
    last_date = df.index.max()
    future_dates = pd.date_range(start=last_date + timedelta(days=1), 
                                periods=forecast_periods, freq='D')
    
    # Predict future values
    future_X = np.arange(len(df), len(df) + forecast_periods).reshape(-1, 1)
    future_trend = model.predict(future_X)
    
    # Add seasonal component
    future_seasonal = [weekly_pattern[date.dayofweek()] for date in future_dates]
    future_predictions = future_trend + future_seasonal
    
    # Calculate seasonality strength
    seasonal_strength = np.std(weekly_pattern) / np.std(df['daily_quantity'])
    
    return {
        "forecast": [
            {
                "date": date.strftime('%Y-%m-%d'),
                "predicted_quantity": float(pred),
                "trend_component": float(trend),
                "seasonal_component": float(seasonal)
            }
            for date, pred, trend, seasonal in zip(future_dates, future_predictions, future_trend, future_seasonal)
        ],
        "seasonal_pattern": {
            "monday": float(weekly_pattern[0]),
            "tuesday": float(weekly_pattern[1]),
            "wednesday": float(weekly_pattern[2]),
            "thursday": float(weekly_pattern[3]),
            "friday": float(weekly_pattern[4]),
            "saturday": float(weekly_pattern[5]),
            "sunday": float(weekly_pattern[6])
        },
        "model_metrics": {
            "seasonal_strength": float(seasonal_strength),
            "trend_slope": float(model.coef_[0]),
            "best_day": weekly_pattern.idxmax(),
            "worst_day": weekly_pattern.idxmin()
        }
    }

@router.get("/reorder-suggestion")
def get_reorder_suggestion(
    medicine_id: int = Query(..., description="Medicine ID to analyze"),
    days: int = Query(30, description="Historical days to analyze"),
    lead_time_days: int = Query(7, description="Supplier lead time in days"),
    safety_stock_days: int = Query(3, description="Safety stock in days"),
    db: Session = Depends(get_db),
    user=Depends(require_roles("admin", "pharmacist"))
):
    """Generate reorder suggestions based on demand forecasting"""
    
    # Get current stock
    stock_rows = db.execute(text("""
        SELECT SUM(QuantityAvailable) as current_stock
        FROM Stock
        WHERE MedicineID = :medicine_id
    """), {"medicine_id": medicine_id})
    
    current_stock = stock_rows.mappings().first()['current_stock'] or 0
    
    # Get forecast
    forecast_data = get_simple_forecast(medicine_id, days, lead_time_days + safety_stock_days, db, user)
    
    if "error" in forecast_data:
        return {"error": forecast_data["error"]}
    
    # Calculate demand during lead time + safety stock
    forecast_demand = sum(item['predicted_quantity'] for item in forecast_data['forecast'])
    
    # Calculate reorder point and quantity
    reorder_point = forecast_demand
    suggested_reorder_quantity = max(0, reorder_point - current_stock)
    
    # Get historical reorder level
    reorder_level_rows = db.execute(text("""
        SELECT AVG(ReorderLevel) as avg_reorder_level
        FROM Stock
        WHERE MedicineID = :medicine_id
    """), {"medicine_id": medicine_id})
    
    avg_reorder_level = reorder_level_rows.mappings().first()['avg_reorder_level'] or 0
    
    # Risk assessment
    if current_stock <= reorder_point:
        risk_level = "HIGH"
        urgency = "Immediate reorder required"
    elif current_stock <= reorder_point * 1.5:
        risk_level = "MEDIUM"
        urgency = "Reorder within 2-3 days"
    else:
        risk_level = "LOW"
        urgency = "Monitor stock levels"
    
    return {
        "current_stock": int(current_stock),
        "reorder_point": int(reorder_point),
        "suggested_reorder_quantity": int(suggested_reorder_quantity),
        "forecasted_demand": float(forecast_demand),
        "lead_time_days": lead_time_days,
        "safety_stock_days": safety_stock_days,
        "risk_assessment": {
            "level": risk_level,
            "urgency": urgency,
            "days_until_stockout": int(current_stock / (forecast_demand / (lead_time_days + safety_stock_days))) if forecast_demand > 0 else 999
        },
        "comparison": {
            "current_vs_historical_reorder": int(current_stock - avg_reorder_level),
            "suggested_vs_historical": int(suggested_reorder_quantity - avg_reorder_level)
        }
    }

@router.get("/demand-patterns")
def get_demand_patterns(
    medicine_id: int = Query(..., description="Medicine ID to analyze"),
    days: int = Query(90, description="Historical days to analyze"),
    db: Session = Depends(get_db),
    user=Depends(require_roles("admin", "pharmacist"))
):
    """Analyze demand patterns and trends"""
    start_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
    
    # Get historical data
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
    
    if len(data) < 7:
        return {"error": "Insufficient data for pattern analysis"}
    
    # Convert to DataFrame
    df = pd.DataFrame(data)
    df['sale_date'] = pd.to_datetime(df['sale_date'])
    df = df.set_index('sale_date')
    
    # Fill missing dates with 0
    date_range = pd.date_range(start=df.index.min(), end=df.index.max(), freq='D')
    df = df.reindex(date_range, fill_value=0)
    
    # Add time features
    df['day_of_week'] = df.index.dayofweek
    df['week_of_year'] = df.index.isocalendar().week
    df['month'] = df.index.month
    
    # Analyze patterns
    weekly_pattern = df.groupby('day_of_week')['daily_quantity'].agg(['mean', 'std']).to_dict()
    monthly_pattern = df.groupby('month')['daily_quantity'].agg(['mean', 'std']).to_dict()
    
    # Trend analysis
    X = np.arange(len(df)).reshape(-1, 1)
    y = df['daily_quantity'].values
    model = LinearRegression()
    model.fit(X, y)
    
    # Volatility analysis
    df['rolling_std'] = df['daily_quantity'].rolling(window=7).std()
    avg_volatility = df['rolling_std'].mean()
    
    # Identify peak and low periods
    weekly_avg = df.groupby('day_of_week')['daily_quantity'].mean()
    peak_day = weekly_avg.idxmax()
    low_day = weekly_avg.idxmin()
    
    return {
        "trend_analysis": {
            "slope": float(model.coef_[0]),
            "trend_direction": "Increasing" if model.coef_[0] > 0 else "Decreasing" if model.coef_[0] < 0 else "Stable",
            "r_squared": float(model.score(X, y))
        },
        "weekly_patterns": {
            "peak_day": int(peak_day),
            "low_day": int(low_day),
            "day_of_week_means": {str(k): float(v) for k, v in weekly_pattern['mean'].items()},
            "day_of_week_std": {str(k): float(v) for k, v in weekly_pattern['std'].items()}
        },
        "monthly_patterns": {
            "monthly_means": {str(k): float(v) for k, v in monthly_pattern['mean'].items()},
            "monthly_std": {str(k): float(v) for k, v in monthly_pattern['std'].items()}
        },
        "volatility": {
            "average_volatility": float(avg_volatility),
            "volatility_trend": "Increasing" if df['rolling_std'].iloc[-7:].mean() > df['rolling_std'].iloc[:7].mean() else "Decreasing"
        },
        "demand_characteristics": {
            "mean_daily_demand": float(df['daily_quantity'].mean()),
            "std_daily_demand": float(df['daily_quantity'].std()),
            "coefficient_of_variation": float(df['daily_quantity'].std() / df['daily_quantity'].mean()) if df['daily_quantity'].mean() > 0 else 0,
            "zero_demand_days": int((df['daily_quantity'] == 0).sum()),
            "peak_demand": float(df['daily_quantity'].max())
        }
    }
