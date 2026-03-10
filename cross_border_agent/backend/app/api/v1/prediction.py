# app/api/v1/prediction.py
from fastapi import APIRouter, HTTPException
from typing import List, Dict, Optional
from pydantic import BaseModel, Field
from app.services.trend_predictor import TrendPredictorService

router = APIRouter(prefix="/prediction", tags=["Sales Prediction"])

class SalesHistoryItem(BaseModel):
    date: str = Field(..., example="2024-01-15")
    units_sold: int = Field(..., ge=0)

class ForecastRequest(BaseModel):
    sales_history: List[SalesHistoryItem]
    forecast_days: int = Field(30, ge=7, le=180)
    model: str = Field("prophet", description="prophet | arima | auto")

class ExplosiveItemRequest(BaseModel):
    products: List[Dict]
    warning_days_ahead: int = 7

@router.post("/forecast", summary="Forecast sales with Prophet/ARIMA")
async def forecast_sales(req: ForecastRequest):
    """
    Forecast product sales for the next N days.
    Uses Prophet (default) with MAPE accuracy reporting.
    Target: MAPE < 15%.
    """
    if len(req.sales_history) < 7:
        raise HTTPException(status_code=400, detail="Minimum 7 days of history required")

    history = [{"date": item.date, "units_sold": item.units_sold} for item in req.sales_history]
    predictor = TrendPredictorService()

    if req.model == "arima":
        result = predictor.forecast_with_arima(history, req.forecast_days)
    else:
        result = predictor.forecast_with_prophet(history, req.forecast_days)

    return {"success": True, "data": result}

@router.post("/explosive-items", summary="Detect explosive growth items")
async def detect_explosive_items(req: ExplosiveItemRequest):
    """
    Detect products with explosive sales growth (>50% week-over-week).
    Issues early warning 7 days before projected stockout.
    """
    predictor = TrendPredictorService()
    alerts = predictor.detect_explosive_items(req.products, req.warning_days_ahead)
    return {
        "success": True,
        "data": alerts,
        "total_alerts": len(alerts),
        "critical_count": sum(1 for a in alerts if a["severity"] == "critical"),
    }

@router.get("/demo-forecast", summary="Demo forecast with sample data")
async def demo_forecast():
    """Returns a demo forecast using synthetic sales data."""
    import random
    from datetime import datetime, timedelta

    # Generate 90 days of synthetic data with upward trend + weekly seasonality
    history = []
    base = 50
    for i in range(90):
        date = (datetime.utcnow() - timedelta(days=90 - i)).strftime("%Y-%m-%d")
        day_of_week = (datetime.utcnow() - timedelta(days=90 - i)).weekday()
        seasonal = 1.3 if day_of_week in [5, 6] else 1.0
        trend = 1 + i * 0.005
        noise = random.uniform(0.85, 1.15)
        units = max(0, int(base * trend * seasonal * noise))
        history.append({"date": date, "units_sold": units})

    predictor = TrendPredictorService()
    result = predictor.forecast_with_prophet(history, forecast_days=30)
    return {"success": True, "data": result, "note": "Demo data with synthetic sales history"}
