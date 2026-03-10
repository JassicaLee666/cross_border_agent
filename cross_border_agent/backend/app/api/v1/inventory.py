# app/api/v1/inventory.py
from fastapi import APIRouter, HTTPException
from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field
from app.services.inventory_manager import InventoryManagerService

router = APIRouter(prefix="/inventory", tags=["Inventory Management"])

class SalesHistoryItem(BaseModel):
    date: str
    units_sold: int = 0
    revenue: float = 0.0

class StockoutPredictionRequest(BaseModel):
    current_stock: int = Field(..., ge=0)
    inbound_stock: int = Field(0, ge=0)
    sales_history: List[SalesHistoryItem]
    lead_time_days: int = Field(30, ge=1, le=365)

class SafetyStockRequest(BaseModel):
    avg_daily_demand: float = Field(..., gt=0)
    demand_std: float = Field(..., ge=0)
    avg_lead_time_days: int = Field(..., ge=1)
    lead_time_std: float = Field(2.0, ge=0)
    service_level: float = Field(0.95, ge=0.8, le=0.999)

class EOQRequest(BaseModel):
    avg_daily_demand: float = Field(..., gt=0)
    order_cost: float = Field(50.0, gt=0)
    holding_cost_per_unit_day: float = Field(0.05, gt=0)

class SlowMoverRequest(BaseModel):
    products: List[Dict[str, Any]]
    threshold_days: int = Field(60, ge=1)

@router.post("/predict-stockout", summary="Predict stockout date")
async def predict_stockout(req: StockoutPredictionRequest):
    """
    Predict when a product will run out of stock.
    Returns recommended reorder date and quantity.
    """
    manager = InventoryManagerService()
    history = [item.model_dump() for item in req.sales_history]
    result = manager.predict_stockout(
        req.current_stock,
        req.inbound_stock,
        history,
        req.lead_time_days,
    )
    return {"success": True, "data": result}

@router.post("/safety-stock", summary="Calculate safety stock")
async def calculate_safety_stock(req: SafetyStockRequest):
    """
    Calculate optimal safety stock and reorder point using statistical method.
    """
    result = InventoryManagerService.calculate_safety_stock(
        req.avg_daily_demand,
        req.demand_std,
        req.avg_lead_time_days,
        req.lead_time_std,
        req.service_level,
    )
    return {"success": True, "data": result}

@router.post("/eoq", summary="Calculate Economic Order Quantity")
async def calculate_eoq(req: EOQRequest):
    """Calculate EOQ to minimize total inventory cost."""
    result = InventoryManagerService.calculate_reorder_quantity(
        req.avg_daily_demand,
        req.order_cost,
        req.holding_cost_per_unit_day,
    )
    return {"success": True, "data": result}

@router.post("/slow-movers", summary="Identify slow-moving inventory")
async def detect_slow_movers(req: SlowMoverRequest):
    """
    Identify slow-moving and dead stock items (turnover > threshold days).
    Returns clearance recommendations.
    """
    manager = InventoryManagerService()
    result = manager.detect_slow_movers(req.products, req.threshold_days)
    return {
        "success": True,
        "data": result,
        "total_slow_movers": len(result),
    }

@router.post("/abc-analysis", summary="ABC inventory analysis")
async def abc_analysis(products: List[Dict[str, Any]]):
    """
    Perform ABC analysis to categorize inventory by revenue contribution.
    A = top 20% products, 80% revenue. B = 30%, 15%. C = 50%, 5%.
    """
    manager = InventoryManagerService()
    result = manager.optimize_inventory_portfolio(products)
    return {"success": True, "data": result}
