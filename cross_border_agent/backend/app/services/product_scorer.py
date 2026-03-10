# app/services/product_scorer.py
"""
Product Scoring Engine
Composite 5-dimension scoring for product selection.
Dimensions: Demand(30%), Competition(25%), Profit(25%), Trend(10%), Supply(10%)
"""
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from loguru import logger
from app.config import settings


@dataclass
class ScoringInput:
    # Demand signals
    monthly_search_volume: int = 0
    monthly_sales_estimate: int = 0
    avg_bsr_rank: int = 999999

    # Competition signals
    competitor_count: int = 10
    avg_competitor_reviews: int = 500
    avg_competitor_rating: float = 4.0
    entry_barrier_score: float = 50.0

    # Profit signals
    profit_margin: float = 0.0
    roi: float = 0.0
    selling_price: float = 20.0

    # Trend signals
    trend_score: float = 50.0        # Google Trends 0-100
    trend_growth_rate: float = 0.0   # MoM growth %

    # Supply signals
    supplier_availability: float = 80.0   # 0-100
    lead_time_days: int = 30
    moq: int = 500


class ProductScorerService:

    # ─── Dimension Weights ─────────────────────────────────────────────────
    WEIGHTS = {
        "demand": settings.SCORE_WEIGHT_DEMAND,
        "competition": settings.SCORE_WEIGHT_COMPETITION,
        "profit": settings.SCORE_WEIGHT_PROFIT,
        "trend": settings.SCORE_WEIGHT_TREND,
        "supply": settings.SCORE_WEIGHT_SUPPLY,
    }

    # ─── Scoring Functions ─────────────────────────────────────────────────

    @staticmethod
    def _score_demand(inp: ScoringInput) -> float:
        """Score 0-100 based on search volume, estimated sales, and BSR."""
        # Search volume (0-40 pts)
        if inp.monthly_search_volume >= 50000:
            sv_score = 40
        elif inp.monthly_search_volume >= 10000:
            sv_score = 25 + (inp.monthly_search_volume - 10000) / 40000 * 15
        elif inp.monthly_search_volume >= 1000:
            sv_score = 10 + (inp.monthly_search_volume - 1000) / 9000 * 15
        else:
            sv_score = inp.monthly_search_volume / 1000 * 10

        # Monthly sales (0-40 pts)
        if inp.monthly_sales_estimate >= 1000:
            sales_score = 40
        elif inp.monthly_sales_estimate >= 300:
            sales_score = 20 + (inp.monthly_sales_estimate - 300) / 700 * 20
        else:
            sales_score = inp.monthly_sales_estimate / 300 * 20

        # BSR rank (0-20 pts): lower rank = better
        if inp.avg_bsr_rank <= 1000:
            bsr_score = 20
        elif inp.avg_bsr_rank <= 10000:
            bsr_score = 10 + (10000 - inp.avg_bsr_rank) / 9000 * 10
        elif inp.avg_bsr_rank <= 100000:
            bsr_score = (100000 - inp.avg_bsr_rank) / 90000 * 10
        else:
            bsr_score = 0

        return round(min(100, sv_score + sales_score + bsr_score), 1)

    @staticmethod
    def _score_competition(inp: ScoringInput) -> float:
        """Score 0-100. Higher score = lower competition = better opportunity."""
        # Invert entry barrier score (low barrier = high score)
        barrier_score = max(0, 100 - inp.entry_barrier_score)

        # Competitor review count (fewer reviews = easier entry)
        if inp.avg_competitor_reviews < 100:
            review_score = 100
        elif inp.avg_competitor_reviews < 500:
            review_score = 60 + (500 - inp.avg_competitor_reviews) / 400 * 40
        elif inp.avg_competitor_reviews < 2000:
            review_score = 20 + (2000 - inp.avg_competitor_reviews) / 1500 * 40
        else:
            review_score = max(0, 20 - (inp.avg_competitor_reviews - 2000) / 1000 * 10)

        # Weighted average
        return round(min(100, barrier_score * 0.5 + review_score * 0.5), 1)

    @staticmethod
    def _score_profit(inp: ScoringInput) -> float:
        """Score 0-100 based on margin, ROI, and price point."""
        # Margin score (0-50 pts)
        if inp.profit_margin >= 40:
            margin_score = 50
        elif inp.profit_margin >= 25:
            margin_score = 30 + (inp.profit_margin - 25) / 15 * 20
        elif inp.profit_margin >= 15:
            margin_score = 15 + (inp.profit_margin - 15) / 10 * 15
        elif inp.profit_margin >= 0:
            margin_score = inp.profit_margin / 15 * 15
        else:
            margin_score = 0

        # ROI score (0-30 pts)
        if inp.roi >= 100:
            roi_score = 30
        elif inp.roi >= 50:
            roi_score = 15 + (inp.roi - 50) / 50 * 15
        elif inp.roi >= 0:
            roi_score = inp.roi / 50 * 15
        else:
            roi_score = 0

        # Price point (0-20 pts): sweet spot $15-$60 for FBA
        price = inp.selling_price
        if 15 <= price <= 60:
            price_score = 20
        elif 10 <= price < 15 or 60 < price <= 100:
            price_score = 12
        elif price > 100:
            price_score = 8
        else:
            price_score = 5

        return round(min(100, margin_score + roi_score + price_score), 1)

    @staticmethod
    def _score_trend(inp: ScoringInput) -> float:
        """Score 0-100 based on Google Trends and growth rate."""
        trend_s = inp.trend_score  # already 0-100

        # Growth rate bonus
        if inp.trend_growth_rate >= 50:
            growth_bonus = 20
        elif inp.trend_growth_rate >= 20:
            growth_bonus = 10
        elif inp.trend_growth_rate >= 0:
            growth_bonus = 5
        else:
            growth_bonus = max(-20, inp.trend_growth_rate)

        return round(min(100, max(0, trend_s + growth_bonus)), 1)

    @staticmethod
    def _score_supply(inp: ScoringInput) -> float:
        """Score 0-100 based on supplier availability, lead time, MOQ."""
        # Availability (0-40 pts)
        avail_score = inp.supplier_availability * 0.4

        # Lead time (0-40 pts): shorter = better
        if inp.lead_time_days <= 15:
            lead_score = 40
        elif inp.lead_time_days <= 30:
            lead_score = 25 + (30 - inp.lead_time_days) / 15 * 15
        elif inp.lead_time_days <= 60:
            lead_score = 10 + (60 - inp.lead_time_days) / 30 * 15
        else:
            lead_score = 0

        # MOQ (0-20 pts): lower MOQ = less capital risk
        if inp.moq <= 100:
            moq_score = 20
        elif inp.moq <= 500:
            moq_score = 10 + (500 - inp.moq) / 400 * 10
        elif inp.moq <= 1000:
            moq_score = (1000 - inp.moq) / 500 * 10
        else:
            moq_score = 0

        return round(min(100, avail_score + lead_score + moq_score), 1)

    # ─── Main Scoring Method ───────────────────────────────────────────────

    def score_product(self, inp: ScoringInput) -> Dict[str, Any]:
        demand = self._score_demand(inp)
        competition = self._score_competition(inp)
        profit = self._score_profit(inp)
        trend = self._score_trend(inp)
        supply = self._score_supply(inp)

        composite = round(
            demand * self.WEIGHTS["demand"]
            + competition * self.WEIGHTS["competition"]
            + profit * self.WEIGHTS["profit"]
            + trend * self.WEIGHTS["trend"]
            + supply * self.WEIGHTS["supply"],
            1,
        )

        grade = self._grade(composite)
        return {
            "composite_score": composite,
            "grade": grade["grade"],
            "grade_label": grade["label"],
            "dimension_scores": {
                "demand": {"score": demand, "weight": self.WEIGHTS["demand"]},
                "competition": {"score": competition, "weight": self.WEIGHTS["competition"]},
                "profit": {"score": profit, "weight": self.WEIGHTS["profit"]},
                "trend": {"score": trend, "weight": self.WEIGHTS["trend"]},
                "supply": {"score": supply, "weight": self.WEIGHTS["supply"]},
            },
            "recommendation": grade["recommendation"],
        }

    @staticmethod
    def _grade(score: float) -> Dict[str, str]:
        if score >= 80:
            return {"grade": "A+", "label": "Top Pick", "recommendation": "🟢 Strongly recommend. Prioritize for launch."}
        elif score >= 70:
            return {"grade": "A", "label": "Excellent", "recommendation": "🟢 Excellent candidate. Proceed with validation."}
        elif score >= 60:
            return {"grade": "B", "label": "Good", "recommendation": "🟡 Good candidate. Minor risks to manage."}
        elif score >= 50:
            return {"grade": "C", "label": "Average", "recommendation": "🟡 Average. Requires differentiation strategy."}
        elif score >= 40:
            return {"grade": "D", "label": "Below Average", "recommendation": "🟠 Risky. Only proceed with clear edge."}
        else:
            return {"grade": "F", "label": "Poor", "recommendation": "🔴 Not recommended. Find alternative."}

    def rank_products(self, products: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Score and rank a list of products, returning top 10."""
        scored = []
        for p in products:
            inp = ScoringInput(
                monthly_search_volume=p.get("monthly_search_volume", 0),
                monthly_sales_estimate=p.get("monthly_sales_estimate", 0),
                avg_bsr_rank=p.get("avg_bsr_rank", 999999),
                competitor_count=p.get("competitor_count", 10),
                avg_competitor_reviews=p.get("avg_competitor_reviews", 500),
                avg_competitor_rating=p.get("avg_competitor_rating", 4.0),
                entry_barrier_score=p.get("entry_barrier_score", 50),
                profit_margin=p.get("profit_margin", 0),
                roi=p.get("roi", 0),
                selling_price=p.get("selling_price", 20),
                trend_score=p.get("trend_score", 50),
                trend_growth_rate=p.get("trend_growth_rate", 0),
                supplier_availability=p.get("supplier_availability", 80),
                lead_time_days=p.get("lead_time_days", 30),
                moq=p.get("moq", 500),
            )
            score_result = self.score_product(inp)
            scored.append({**p, **score_result})

        scored.sort(key=lambda x: x["composite_score"], reverse=True)
        return scored[:10]
