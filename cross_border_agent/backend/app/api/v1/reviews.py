# app/api/v1/reviews.py
from fastapi import APIRouter, HTTPException
from typing import List, Optional
from pydantic import BaseModel, Field
from app.services.review_analyzer import ReviewAnalyzerService

router = APIRouter(prefix="/reviews", tags=["Review Management"])

class ReviewItem(BaseModel):
    rating: float = Field(..., ge=1, le=5)
    title: Optional[str] = ""
    body: str = ""
    verified_purchase: bool = False
    platform_review_id: Optional[str] = None

class ReplyRequest(BaseModel):
    review: ReviewItem
    brand_name: str = "Our Brand"
    tone: str = Field("professional", description="professional | friendly | apologetic")

class BatchAnalyzeRequest(BaseModel):
    reviews: List[ReviewItem]

@router.post("/analyze", summary="Analyze a single review")
async def analyze_review(review: ReviewItem):
    """
    Analyze a product review for sentiment, key issues, and product aspects.
    Returns structured analysis with sentiment score (-1 to +1).
    """
    analyzer = ReviewAnalyzerService()
    result = await analyzer.analyze_review(review.model_dump())
    return {"success": True, "data": result}

@router.post("/generate-reply", summary="Generate AI seller reply")
async def generate_reply(req: ReplyRequest):
    """
    Generate a contextually appropriate seller reply for a product review.
    Tone can be professional, friendly, or apologetic.
    """
    analyzer = ReviewAnalyzerService()
    analysis = await analyzer.analyze_review(req.review.model_dump())
    enriched_review = {**req.review.model_dump(), **analysis}
    reply = await analyzer.generate_reply(enriched_review, req.brand_name, req.tone)
    return {
        "success": True,
        "data": {
            "review_analysis": analysis,
            "generated_reply": reply,
            "word_count": len(reply.split()),
        },
    }

@router.post("/batch-analyze", summary="Batch analyze reviews")
async def batch_analyze(req: BatchAnalyzeRequest):
    """
    Analyze multiple reviews in parallel and return aggregated insights.
    Processes up to 100 reviews with concurrent rate limiting.
    """
    if len(req.reviews) > 100:
        raise HTTPException(status_code=400, detail="Maximum 100 reviews per batch")
    analyzer = ReviewAnalyzerService()
    reviews_dicts = [r.model_dump() for r in req.reviews]
    analyzed = await analyzer.batch_analyze(reviews_dicts)
    insights = analyzer.aggregate_insights(analyzed)
    return {
        "success": True,
        "data": {
            "insights": insights,
            "analyzed_reviews": analyzed,
        },
    }
