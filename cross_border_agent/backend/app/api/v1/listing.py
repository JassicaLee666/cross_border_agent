# app/api/v1/listing.py
from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from pydantic import BaseModel, Field
from app.services.listing_optimizer import ListingOptimizerService, LANGUAGE_CONFIGS

router = APIRouter(prefix="/listing", tags=["Listing Optimization"])

class ListingGenerateRequest(BaseModel):
    product_title: str = Field(..., min_length=3)
    category: str = "General"
    features: List[str] = []
    target_audience: str = "General consumers"
    price: Optional[float] = None
    language: str = "en"
    platform: str = "amazon"
    seo_keywords: List[str] = []

class MultiLanguageRequest(BaseModel):
    product_title: str
    category: str = "General"
    features: List[str] = []
    target_languages: List[str] = Field(default=["en", "es", "de"])

class OptimizeRequest(BaseModel):
    existing_listing: dict
    improvement_areas: List[str] = ["title", "bullets", "keywords"]

@router.post("/generate", summary="Generate AI-powered listing")
async def generate_listing(req: ListingGenerateRequest):
    """
    Generate a complete Amazon/eBay listing using GPT-4.
    Includes title, 5 bullet points, description, and SEO keywords.
    """
    if req.language not in LANGUAGE_CONFIGS:
        raise HTTPException(status_code=400, detail=f"Unsupported language: {req.language}")
    optimizer = ListingOptimizerService()
    product_info = {
        "title": req.product_title,
        "category": req.category,
        "features": req.features,
        "target_audience": req.target_audience,
        "price": req.price,
    }
    result = await optimizer.generate_listing(
        product_info,
        language=req.language,
        platform=req.platform,
        seo_keywords=req.seo_keywords,
    )
    return {"success": True, "data": result}

@router.post("/translate", summary="Generate multilingual listings")
async def translate_listing(req: MultiLanguageRequest):
    """
    Generate product listings in multiple languages simultaneously.
    Supports: en, es, de, fr, ja, it, pt.
    """
    optimizer = ListingOptimizerService()
    product_info = {
        "title": req.product_title,
        "category": req.category,
        "features": req.features,
    }
    result = await optimizer.translate_listing(
        listing={},
        target_languages=req.target_languages,
        product_info=product_info,
    )
    return {"success": True, "data": result, "languages_generated": list(result.keys())}

@router.post("/optimize", summary="Optimize existing listing")
async def optimize_listing(req: OptimizeRequest):
    """
    Improve an existing listing based on quality score analysis.
    """
    optimizer = ListingOptimizerService()
    result = await optimizer.optimize_existing_listing(
        req.existing_listing,
        req.improvement_areas,
    )
    return {"success": True, "data": result}

@router.get("/languages", summary="Supported languages")
async def get_languages():
    """List all supported listing languages and their marketplaces."""
    return {
        "success": True,
        "data": [
            {"code": code, **config}
            for code, config in LANGUAGE_CONFIGS.items()
        ],
    }
