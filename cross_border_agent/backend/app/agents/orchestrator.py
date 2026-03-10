# app/agents/orchestrator.py
"""
Master Orchestrator Agent
Coordinates all sub-agents based on user intent.
"""
import asyncio
import json
from typing import Dict, Any, List, Optional
from loguru import logger

from app.agents.base_agent import BaseAgent
from app.services.amazon_crawler import AmazonCrawler
from app.services.competitor_analyzer import CompetitorAnalyzer
from app.services.profit_calculator import ProfitCalculatorService
from app.services.product_scorer import ProductScorerService
from app.services.listing_optimizer import ListingOptimizerService
from app.services.seo_optimizer import SEOOptimizerService
from app.services.trend_predictor import TrendPredictorService
from app.services.ad_optimizer import AdOptimizerService
from app.services.review_analyzer import ReviewAnalyzerService
from app.services.inventory_manager import InventoryManagerService
from app.services.supplier_evaluator import SupplierEvaluatorService


ORCHESTRATOR_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "search_market",
            "description": "Search Amazon/eBay for products matching a keyword to analyze market opportunity",
            "parameters": {
                "type": "object",
                "properties": {
                    "keyword": {"type": "string", "description": "Product keyword to search"},
                    "marketplace": {"type": "string", "enum": ["US", "UK", "DE", "JP"], "default": "US"},
                    "top_n": {"type": "integer", "default": 10},
                },
                "required": ["keyword"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculate_profit",
            "description": "Calculate product profitability including all costs",
            "parameters": {
                "type": "object",
                "properties": {
                    "selling_price": {"type": "number"},
                    "product_cost": {"type": "number"},
                    "shipping_to_warehouse": {"type": "number"},
                    "category": {"type": "string"},
                    "weight_lbs": {"type": "number"},
                },
                "required": ["selling_price", "product_cost", "shipping_to_warehouse"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "generate_listing",
            "description": "Generate optimized product listing in multiple languages",
            "parameters": {
                "type": "object",
                "properties": {
                    "product_title": {"type": "string"},
                    "category": {"type": "string"},
                    "language": {"type": "string", "enum": ["en", "es", "de", "fr", "ja"], "default": "en"},
                    "keywords": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["product_title"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "analyze_reviews",
            "description": "Analyze product reviews for sentiment and insights",
            "parameters": {
                "type": "object",
                "properties": {
                    "reviews": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "rating": {"type": "number"},
                                "body": {"type": "string"},
                            },
                        },
                    },
                },
                "required": ["reviews"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "forecast_sales",
            "description": "Forecast future sales using time-series prediction",
            "parameters": {
                "type": "object",
                "properties": {
                    "sales_history": {
                        "type": "array",
                        "items": {"type": "object"},
                        "description": "List of {date, units_sold} dicts",
                    },
                    "forecast_days": {"type": "integer", "default": 30},
                },
                "required": ["sales_history"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "optimize_ad_bids",
            "description": "Optimize advertising bids using PID controller",
            "parameters": {
                "type": "object",
                "properties": {
                    "campaign": {"type": "object"},
                    "keywords": {"type": "array", "items": {"type": "object"}},
                },
                "required": ["campaign", "keywords"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "check_inventory",
            "description": "Check inventory status and predict stockout dates",
            "parameters": {
                "type": "object",
                "properties": {
                    "current_stock": {"type": "integer"},
                    "inbound_stock": {"type": "integer", "default": 0},
                    "sales_history": {"type": "array", "items": {"type": "object"}},
                    "lead_time_days": {"type": "integer", "default": 30},
                },
                "required": ["current_stock", "sales_history"],
            },
        },
    },
]


class AgentOrchestrator(BaseAgent):
    """
    Master orchestrator that routes tasks to appropriate services.
    """

    def __init__(self):
        super().__init__(
            name="CrossBorder Agent",
            role=(
                "You are the master AI agent for cross-border e-commerce operations. "
                "You help sellers find profitable products, optimize listings, manage ads, "
                "monitor inventory, and make data-driven business decisions. "
                "You coordinate specialized sub-agents and services to complete complex tasks."
            ),
            tools=ORCHESTRATOR_TOOLS,
        )
        # Initialize all services
        self.crawler = AmazonCrawler()
        self.competitor_analyzer = CompetitorAnalyzer()
        self.profit_calc = ProfitCalculatorService()
        self.product_scorer = ProductScorerService()
        self.listing_optimizer = ListingOptimizerService()
        self.seo_optimizer = SEOOptimizerService()
        self.trend_predictor = TrendPredictorService()
        self.ad_optimizer = AdOptimizerService()
        self.review_analyzer = ReviewAnalyzerService()
        self.inventory_manager = InventoryManagerService()
        self.supplier_evaluator = SupplierEvaluatorService()

        # Register all tool handlers
        self.register_tool("search_market", self._tool_search_market)
        self.register_tool("calculate_profit", self._tool_calculate_profit)
        self.register_tool("generate_listing", self._tool_generate_listing)
        self.register_tool("analyze_reviews", self._tool_analyze_reviews)
        self.register_tool("forecast_sales", self._tool_forecast_sales)
        self.register_tool("optimize_ad_bids", self._tool_optimize_ad_bids)
        self.register_tool("check_inventory", self._tool_check_inventory)

    # ─── Tool Handlers ──────────────────────────────────────────────────

    async def _tool_search_market(
        self, keyword: str, marketplace: str = "US", top_n: int = 10
    ) -> Dict:
        try:
            analysis = await self.competitor_analyzer.analyze_competitors(
                keyword, marketplace, top_n
            )
            return {
                "keyword": keyword,
                "opportunity_score": analysis.get("opportunity_score"),
                "entry_barrier": analysis.get("entry_barrier", {}).get("level"),
                "avg_price": analysis.get("price_analysis", {}).get("mean"),
                "avg_rating": analysis.get("rating_analysis", {}).get("avg_rating"),
                "top_products": analysis.get("products", [])[:3],
                "recommendations": analysis.get("recommendations", []),
            }
        except Exception as e:
            return {"error": str(e)}

    def _tool_calculate_profit(self, selling_price, product_cost, shipping_to_warehouse,
                                category="default", weight_lbs=1.0) -> Dict:
        return self.profit_calc.calculate(
            selling_price=selling_price,
            product_cost=product_cost,
            shipping_to_warehouse=shipping_to_warehouse,
            category=category,
            weight_lbs=weight_lbs,
        )

    async def _tool_generate_listing(self, product_title, category="general",
                                      language="en", keywords=None) -> Dict:
        product_info = {"title": product_title, "category": category}
        return await self.listing_optimizer.generate_listing(
            product_info, language=language, seo_keywords=keywords or []
        )

    async def _tool_analyze_reviews(self, reviews: List[Dict]) -> Dict:
        analyzed = await self.review_analyzer.batch_analyze(reviews)
        return self.review_analyzer.aggregate_insights(analyzed)

    def _tool_forecast_sales(self, sales_history: List[Dict], forecast_days: int = 30) -> Dict:
        return self.trend_predictor.forecast_with_prophet(sales_history, forecast_days)

    def _tool_optimize_ad_bids(self, campaign: Dict, keywords: List[Dict]) -> Dict:
        return self.ad_optimizer.optimize_bids(campaign, keywords)

    def _tool_check_inventory(self, current_stock: int, sales_history: List[Dict],
                               inbound_stock: int = 0, lead_time_days: int = 30) -> Dict:
        return self.inventory_manager.predict_stockout(
            current_stock, inbound_stock, sales_history, lead_time_days
        )

    def get_capabilities(self) -> List[str]:
        return [
            "Market search & competitor analysis",
            "Profit & ROI calculation",
            "Listing generation (7 languages)",
            "SEO keyword optimization",
            "Sales forecasting (Prophet/ARIMA)",
            "Ad bid optimization (PID controller)",
            "Review sentiment analysis & auto-reply",
            "Inventory management & alerts",
            "Supplier evaluation & logistics cost",
        ]

    async def run_full_product_analysis(
        self, keyword: str, marketplace: str = "US"
    ) -> Dict[str, Any]:
        """
        Run a complete product analysis pipeline and return comprehensive report.
        """
        logger.info(f"Running full product analysis for '{keyword}'")

        # Parallel execution of independent analyses
        market_task = self.competitor_analyzer.analyze_competitors(keyword, marketplace, 10)
        trends_task = self.seo_optimizer.analyze_keywords([keyword], marketplace)

        market_result, seo_result = await asyncio.gather(
            market_task, trends_task, return_exceptions=True
        )

        # Use market data to calculate profit
        avg_price = 29.99
        if not isinstance(market_result, Exception):
            avg_price = market_result.get("price_analysis", {}).get("mean", 29.99) or 29.99

        profit = self.profit_calc.calculate(
            selling_price=avg_price,
            product_cost=avg_price * 0.25,
            shipping_to_warehouse=avg_price * 0.05,
        )

        return {
            "keyword": keyword,
            "marketplace": marketplace,
            "market_analysis": market_result if not isinstance(market_result, Exception) else {},
            "seo_analysis": seo_result if not isinstance(seo_result, Exception) else {},
            "profit_analysis": profit,
            "timestamp": __import__("datetime").datetime.utcnow().isoformat(),
        }
