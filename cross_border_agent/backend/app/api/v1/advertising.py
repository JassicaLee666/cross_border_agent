# app/api/v1/advertising.py
from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
from pydantic import BaseModel, Field
from app.services.ad_optimizer import AdOptimizerService

router = APIRouter(prefix="/advertising", tags=["Advertising Optimization"])

class CampaignOptimizeRequest(BaseModel):
    campaign: Dict[str, Any] = Field(..., example={
        "id": "camp-001",
        "target_acos": 25.0,
    })
    keywords: List[Dict[str, Any]] = Field(..., example=[
        {"keyword": "wireless earbuds", "match_type": "exact",
         "bid": 1.20, "impressions": 5000, "clicks": 150,
         "spend": 180.0, "sales": 720.0, "orders": 12},
    ])

class ABTestRequest(BaseModel):
    test_name: str
    test_type: str = "title"
    variant_a: Dict[str, Any]  # {impressions, conversions, ...}
    variant_b: Dict[str, Any]

class BudgetAllocationRequest(BaseModel):
    total_budget: float = Field(..., gt=0)
    campaigns: List[Dict[str, Any]]

@router.post("/optimize-bids", summary="Optimize keyword bids with PID controller")
async def optimize_bids(req: CampaignOptimizeRequest):
    """
    Optimize Amazon PPC keyword bids using PID control theory.
    Automatically adjusts bids to hit target ACoS.
    """
    optimizer = AdOptimizerService()
    result = optimizer.optimize_bids(req.campaign, req.keywords)
    return {"success": True, "data": result}

@router.post("/ab-test", summary="Analyze A/B test statistical significance")
async def analyze_ab_test(req: ABTestRequest):
    """
    Determine statistical significance of an A/B test using Z-test for proportions.
    Returns winner, confidence level, and recommendation.
    """
    optimizer = AdOptimizerService()
    test_data = {
        "test_name": req.test_name,
        "test_type": req.test_type,
        "variant_a": req.variant_a,
        "variant_b": req.variant_b,
    }
    result = optimizer.run_ab_test_analysis(test_data)
    return {"success": True, "data": result}

@router.post("/allocate-budget", summary="Intelligently allocate ad budget")
async def allocate_budget(req: BudgetAllocationRequest):
    """
    Allocate advertising budget across campaigns proportionally by ROAS.
    Higher-performing campaigns receive larger budget shares.
    """
    optimizer = AdOptimizerService()
    result = optimizer.allocate_budget(req.total_budget, req.campaigns)
    return {
        "success": True,
        "data": result,
        "total_budget": req.total_budget,
        "campaigns_count": len(result),
    }

@router.get("/demo-optimization", summary="Demo bid optimization")
async def demo_optimization():
    """Demo bid optimization with sample campaign data."""
    optimizer = AdOptimizerService()
    campaign = {"id": "demo-campaign", "target_acos": 25.0}
    keywords = [
        {"keyword": "bluetooth headphones", "match_type": "exact",
         "bid": 1.50, "impressions": 8000, "clicks": 200, "spend": 300.0, "sales": 1200.0, "orders": 20},
        {"keyword": "wireless earphones", "match_type": "phrase",
         "bid": 0.80, "impressions": 5000, "clicks": 100, "spend": 80.0, "sales": 240.0, "orders": 4},
        {"keyword": "sport earbuds cheap", "match_type": "broad",
         "bid": 0.60, "impressions": 3000, "clicks": 30, "spend": 18.0, "sales": 0, "orders": 0},
    ]
    result = optimizer.optimize_bids(campaign, keywords)
    return {"success": True, "data": result}
