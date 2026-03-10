# app/api/v1/supply_chain.py
from fastapi import APIRouter, HTTPException, Query
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from app.services.supplier_evaluator import SupplierEvaluatorService, LOGISTICS_MODES

router = APIRouter(prefix="/supply-chain", tags=["Supply Chain"])

class SupplierData(BaseModel):
    id: Optional[str] = None
    name: str
    unit_price: float = 0.0
    market_avg_price: Optional[float] = None
    defect_rate_pct: float = 2.0
    certifications: List[str] = []
    platform_rating: float = 4.0
    on_time_delivery_rate_pct: float = 90.0
    lead_time_days: int = 30
    has_tracking: bool = True
    avg_response_hours: float = 24.0
    english_support: bool = True
    accepts_returns: bool = False
    years_in_business: int = 3
    moq: int = 100
    payment_terms: Optional[str] = None

class LogisticsCostRequest(BaseModel):
    weight_kg: float = Field(..., gt=0)
    volume_cbm: float = Field(..., gt=0)
    mode: str = Field("sea_lcl", description="express|air|rail|sea_lcl|sea_fcl")
    destination: str = "US"
    quantity: int = Field(100, gt=0)

class LogisticsRecommendRequest(BaseModel):
    weight_kg: float = Field(..., gt=0)
    volume_cbm: float = Field(..., gt=0)
    deadline_days: Optional[int] = None
    budget_usd: Optional[float] = None
    quantity: int = Field(100, gt=0)

@router.post("/evaluate-supplier", summary="Evaluate single supplier")
async def evaluate_supplier(supplier: SupplierData):
    """
    Score a supplier across 4 dimensions: Price(35%), Quality(30%),
    Delivery(20%), Service(15%). Returns tier (Gold/Silver/Bronze).
    """
    evaluator = SupplierEvaluatorService()
    result = evaluator.evaluate_supplier(supplier.model_dump())
    return {"success": True, "data": result}

@router.post("/rank-suppliers", summary="Rank multiple suppliers")
async def rank_suppliers(suppliers: List[SupplierData]):
    """
    Evaluate and rank multiple suppliers by composite score.
    Returns sorted list with Gold/Silver/Bronze tier assignments.
    """
    if len(suppliers) > 20:
        raise HTTPException(status_code=400, detail="Maximum 20 suppliers per request")
    evaluator = SupplierEvaluatorService()
    result = evaluator.rank_suppliers([s.model_dump() for s in suppliers])
    return {
        "success": True,
        "data": result,
        "gold_suppliers": sum(1 for r in result if r["tier"] == "gold"),
        "silver_suppliers": sum(1 for r in result if r["tier"] == "silver"),
    }

@router.post("/logistics-cost", summary="Calculate logistics cost")
async def calculate_logistics_cost(req: LogisticsCostRequest):
    """
    Calculate shipping cost for different logistics modes.
    Supports: express, air, rail, sea_lcl, sea_fcl.
    """
    evaluator = SupplierEvaluatorService()
    result = evaluator.calculate_logistics_cost(
        req.weight_kg, req.volume_cbm, req.mode, req.destination, req.quantity
    )
    return {"success": True, "data": result}

@router.post("/recommend-logistics", summary="Recommend best logistics route")
async def recommend_logistics(req: LogisticsRecommendRequest):
    """
    Recommend best logistics options based on weight, deadline, and budget constraints.
    Compares all modes and ranks by cost-speed score.
    """
    evaluator = SupplierEvaluatorService()
    results = []
    for mode in LOGISTICS_MODES:
        calc = evaluator.calculate_logistics_cost(
            req.weight_kg, req.volume_cbm, mode, quantity=req.quantity
        )
        if "error" in calc:
            continue
        if req.deadline_days and calc["transit_days"][1] > req.deadline_days:
            continue
        if req.budget_usd and calc["total_cost_usd"] > req.budget_usd:
            continue
        cost_score = max(0, 100 - calc["total_cost_usd"] / 50)
        speed_score = max(0, 100 - calc["transit_days"][1] * 2)
        calc["score"] = round(cost_score * 0.6 + speed_score * 0.4, 1)
        results.append(calc)
    results.sort(key=lambda x: x["score"], reverse=True)
    return {
        "success": True,
        "data": results,
        "recommended": results[0] if results else None,
        "total_options": len(results),
    }

@router.get("/logistics-modes", summary="List all logistics modes")
async def get_logistics_modes():
    """List all available logistics modes with base rates."""
    return {"success": True, "data": LOGISTICS_MODES}
