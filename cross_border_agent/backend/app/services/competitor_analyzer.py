# app/services/competitor_analyzer.py
"""
Competitor Analysis Engine
Analyzes competitor products: price, ratings, sales, advertising strategy.
"""
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import statistics
import asyncio

from loguru import logger
from app.services.amazon_crawler import AmazonCrawler


class CompetitorAnalyzer:

    def __init__(self):
        self.crawler = AmazonCrawler()

    async def analyze_competitors(
        self,
        keyword: str,
        marketplace: str = "US",
        top_n: int = 10,
    ) -> Dict[str, Any]:
        """
        Perform full competitor analysis for a keyword/niche.
        Returns structured competitive intelligence report.
        """
        logger.info(f"Starting competitor analysis for '{keyword}' in {marketplace}")

        # Fetch top products
        products = await self.crawler.search_items(keyword, marketplace, item_count=top_n)

        if not products:
            return {"error": "No products found", "keyword": keyword}

        analysis = {
            "keyword": keyword,
            "marketplace": marketplace,
            "analyzed_at": datetime.utcnow().isoformat(),
            "total_competitors": len(products),
            "products": products,
            "price_analysis": self._analyze_prices(products),
            "rating_analysis": self._analyze_ratings(products),
            "market_share": self._estimate_market_share(products),
            "entry_barrier": self._calculate_entry_barrier(products),
            "opportunity_score": 0.0,
            "recommendations": [],
        }

        analysis["opportunity_score"] = self._calculate_opportunity_score(analysis)
        analysis["recommendations"] = self._generate_recommendations(analysis)

        return analysis

    def _analyze_prices(self, products: List[Dict]) -> Dict[str, Any]:
        prices = [p["price"] for p in products if p.get("price")]
        if not prices:
            return {}
        return {
            "min": min(prices),
            "max": max(prices),
            "mean": round(statistics.mean(prices), 2),
            "median": round(statistics.median(prices), 2),
            "stdev": round(statistics.stdev(prices), 2) if len(prices) > 1 else 0,
            "suggested_entry_price": round(statistics.median(prices) * 0.95, 2),
            "price_distribution": self._bucket_prices(prices),
        }

    def _bucket_prices(self, prices: List[float]) -> Dict[str, int]:
        buckets = {"<10": 0, "10-20": 0, "20-50": 0, "50-100": 0, ">100": 0}
        for p in prices:
            if p < 10:
                buckets["<10"] += 1
            elif p < 20:
                buckets["10-20"] += 1
            elif p < 50:
                buckets["20-50"] += 1
            elif p < 100:
                buckets["50-100"] += 1
            else:
                buckets[">100"] += 1
        return buckets

    def _analyze_ratings(self, products: List[Dict]) -> Dict[str, Any]:
        ratings = [p["rating"] for p in products if p.get("rating")]
        review_counts = [p["review_count"] for p in products if p.get("review_count")]
        if not ratings:
            return {}
        return {
            "avg_rating": round(statistics.mean(ratings), 2),
            "min_rating": min(ratings),
            "max_rating": max(ratings),
            "avg_reviews": round(statistics.mean(review_counts), 0) if review_counts else 0,
            "total_reviews": sum(review_counts) if review_counts else 0,
            "high_rated_count": sum(1 for r in ratings if r >= 4.0),
            "low_rated_count": sum(1 for r in ratings if r < 3.5),
        }

    def _estimate_market_share(self, products: List[Dict]) -> List[Dict]:
        sales = [p.get("monthly_sales_estimate", 0) for p in products]
        total = sum(sales) or 1
        result = []
        for i, product in enumerate(products):
            share = round(sales[i] / total * 100, 2)
            result.append({
                "asin": product.get("asin"),
                "title": product.get("title", "")[:60],
                "monthly_sales": sales[i],
                "market_share_pct": share,
            })
        return sorted(result, key=lambda x: x["market_share_pct"], reverse=True)

    def _calculate_entry_barrier(self, products: List[Dict]) -> Dict[str, Any]:
        """
        Entry barrier score 0–100 (higher = harder to enter).
        Factors: avg reviews, avg rating, price range uniformity.
        """
        review_counts = [p["review_count"] for p in products if p.get("review_count")]
        avg_reviews = statistics.mean(review_counts) if review_counts else 0

        # Review barrier (0-40 pts)
        if avg_reviews > 5000:
            review_barrier = 40
        elif avg_reviews > 1000:
            review_barrier = 25
        elif avg_reviews > 200:
            review_barrier = 15
        else:
            review_barrier = 5

        # Rating barrier (0-30 pts) — high avg rating means hard to compete on quality
        ratings = [p["rating"] for p in products if p.get("rating")]
        avg_rating = statistics.mean(ratings) if ratings else 3.0
        rating_barrier = max(0, (avg_rating - 3.0) / 2.0 * 30)

        # Price barrier (0-30 pts) — very cheap products are hard to undercut
        prices = [p["price"] for p in products if p.get("price")]
        avg_price = statistics.mean(prices) if prices else 20
        price_barrier = min(30, max(0, (1 - avg_price / 100) * 30))

        total = round(review_barrier + rating_barrier + price_barrier, 1)
        level = "Low" if total < 30 else "Medium" if total < 60 else "High"

        return {
            "score": total,
            "level": level,
            "review_barrier": round(review_barrier, 1),
            "rating_barrier": round(rating_barrier, 1),
            "price_barrier": round(price_barrier, 1),
        }

    def _calculate_opportunity_score(self, analysis: Dict) -> float:
        """
        Opportunity score 0–100.
        Higher = more opportunity.
        """
        barrier = analysis["entry_barrier"].get("score", 50)
        opportunity = 100 - barrier  # inverse of barrier

        # Bonus if average rating is <4: means quality gap exists
        avg_rating = analysis["rating_analysis"].get("avg_rating", 4.0)
        if avg_rating < 4.0:
            opportunity += 10

        # Bonus if price variance is high: price differentiation possible
        price_stdev = analysis["price_analysis"].get("stdev", 0)
        price_mean = analysis["price_analysis"].get("mean", 1) or 1
        cv = price_stdev / price_mean
        if cv > 0.3:
            opportunity += 5

        return round(min(100, opportunity), 1)

    def _generate_recommendations(self, analysis: Dict) -> List[str]:
        recs = []
        barrier = analysis["entry_barrier"].get("level", "Medium")
        opportunity = analysis["opportunity_score"]
        avg_rating = analysis["rating_analysis"].get("avg_rating", 4.0)
        suggested_price = analysis["price_analysis"].get("suggested_entry_price", 0)

        if opportunity >= 70:
            recs.append(f"🟢 High opportunity niche! Consider entering at ${suggested_price:.2f}.")
        elif opportunity >= 40:
            recs.append(f"🟡 Moderate opportunity. Differentiation required.")
        else:
            recs.append(f"🔴 Highly competitive niche. Consider a sub-category instead.")

        if avg_rating < 4.0:
            recs.append("⭐ Competitors have below-average ratings — quality differentiation opportunity.")

        if barrier == "Low":
            recs.append("🚀 Low entry barrier — fast mover advantage available.")
        elif barrier == "High":
            recs.append("⚠️ High entry barrier — requires significant review velocity strategy.")

        return recs

    async def compare_prices(self, asins: List[str], marketplace: str = "US") -> Dict[str, Any]:
        """Fetch and compare current prices for a list of ASINs."""
        tasks = [self.crawler.get_product_details(asin, marketplace) for asin in asins]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        compared = {}
        for asin, result in zip(asins, results):
            if isinstance(result, dict):
                compared[asin] = {
                    "price": result.get("price"),
                    "title": result.get("title", "")[:80],
                    "rating": result.get("rating"),
                    "review_count": result.get("review_count"),
                }
        return compared
