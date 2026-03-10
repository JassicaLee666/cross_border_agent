# app/api/v1/product_selection.py
from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, List
from pydantic import BaseModel, Field

from app.database import get_db
from app.services.amazon_crawler import AmazonCrawler
from app.services.competitor_analyzer import CompetitorAnalyzer
from app.services.profit_calculator import ProfitCalculatorService
from app.services.product_scorer import ProductScorerService, ScoringInput
from app.services.seo_optimizer import SEOOptimizerService

router = APIRouter(prefix="/products", tags=["Product Selection"])

# ─── Request / Response Schemas ──────────────────────────────────────────────

class ProductSearchRequest(BaseModel):
    keyword: str = Field(..., min_length=2, max_length=200, example="wireless earbuds")
    marketplace: str = Field("US", example="US")
    top_n: int = Field(10, ge=1, le=50)
    min_price: Optional[float] = None
    max_price: Optional[float] = None

class ProfitCalculationRequest(BaseModel):
    selling_price: float = Field(..., gt=0)
    product_cost: float = Field(..., gt=0)
    shipping_to_warehouse: float = Field(..., ge=0)
    platform: str = "amazon_fba"
    category: str = "default"
    weight_lbs: float = Field(1.0, gt=0)
    volume_cbft: float = Field(0.1, gt=0)
    months_in_storage: int = Field(2, ge=0)
    vat_rate: float = Field(0.0, ge=0, le=1)
    import_duty_rate: float = Field(0.025, ge=0, le=1)
    other_costs: float = Field(0.0, ge=0)
    currency: str = "USD"
    monthly_units: int = Field(100, gt=0)

class ProductScoringRequest(BaseModel):
    monthly_search_volume: int = 0
    monthly_sales_estimate: int = 0
    avg_bsr_rank: int = 999999
    competitor_count: int = 10
    avg_competitor_reviews: int = 500
    avg_competitor_rating: float = 4.0
    entry_barrier_score: float = 50.0
    profit_margin: float = 0.0
    roi: float = 0.0
    selling_price: float = 20.0
    trend_score: float = 50.0
    trend_growth_rate: float = 0.0
    supplier_availability: float = 80.0
    lead_time_days: int = 30
    moq: int = 500

# ─── Endpoints ───────────────────────────────────────────────────────────────

@router.post("/search", summary="Search & analyze products")
async def search_products(req: ProductSearchRequest):
    """
    Search products on Amazon and perform competitive analysis.
    Returns ranked products with opportunity scores.
    """
    analyzer = CompetitorAnalyzer()
    try:
        result = await analyzer.analyze_competitors(
            req.keyword, req.marketplace, req.top_n
        )
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        await analyzer.crawler.close()

@router.post("/profit", summary="Calculate product profitability")
async def calculate_profit(req: ProfitCalculationRequest):
    """
    Calculate comprehensive profit breakdown for a product.
    Includes all 8 cost categories and monthly projections.
    """
    result = ProfitCalculatorService.calculate(
        selling_price=req.selling_price,
        product_cost=req.product_cost,
        shipping_to_warehouse=req.shipping_to_warehouse,
        platform=req.platform,
        category=req.category,
        weight_lbs=req.weight_lbs,
        volume_cbft=req.volume_cbft,
        months_in_storage=req.months_in_storage,
        vat_rate=req.vat_rate,
        import_duty_rate=req.import_duty_rate,
        other_costs=req.other_costs,
        currency=req.currency,
        monthly_units=req.monthly_units,
    )
    return {"success": True, "data": result}

@router.post("/score", summary="Score a product opportunity")
async def score_product(req: ProductScoringRequest):
    """
    Calculate composite product selection score across 5 dimensions.
    Provides grade (A+ to F) and actionable recommendations.
    """
    scorer = ProductScorerService()
    inp = ScoringInput(**req.model_dump())
    result = scorer.score_product(inp)
    return {"success": True, "data": result}

@router.post("/rank", summary="Rank multiple products")
async def rank_products(products: List[dict]):
    """Rank a list of products and return top 10."""
    scorer = ProductScorerService()
    ranked = scorer.rank_products(products)
    return {"success": True, "data": ranked, "total": len(ranked)}

@router.get("/keywords", summary="SEO keyword analysis")
async def analyze_keywords(
    keywords: str = Query(..., description="Comma-separated seed keywords"),
    marketplace: str = Query("US"),
    max_keywords: int = Query(20, ge=5, le=50),
):
    """
    Analyze and expand keywords with search volume, competition, and CPC data.
    """
    seed_list = [k.strip() for k in keywords.split(",") if k.strip()][:5]
    if not seed_list:
        raise HTTPException(status_code=400, detail="At least one keyword required")

    seo = SEOOptimizerService()
    result = await seo.analyze_keywords(seed_list, marketplace, max_keywords)
    return {"success": True, "data": result}

@router.get("/trends", summary="Google Trends data")
async def get_trends(
    keywords: str = Query(..., description="Comma-separated keywords"),
    timeframe: str = Query("today 12-m"),
):
    """Fetch Google Trends interest over time for given keywords."""
    kw_list = [k.strip() for k in keywords.split(",")][:5]
    seo = SEOOptimizerService()
    result = await seo.get_google_trends(kw_list, timeframe)
    return {"success": True, "data": result}
