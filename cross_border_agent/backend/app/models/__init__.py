# app/models/__init__.py
from app.models.product import Product, SalesHistory, MarketTrend
from app.models.competitor import Competitor, PriceHistory
from app.models.inventory import Inventory, RestockAlert
from app.models.supplier import Supplier, LogisticsRoute
from app.models.review import Review
from app.models.advertisement import AdCampaign, AdGroup, AdKeyword, ABTest
from app.models.listing import Listing

__all__ = [
    "Product", "SalesHistory", "MarketTrend",
    "Competitor", "PriceHistory",
    "Inventory", "RestockAlert",
    "Supplier", "LogisticsRoute",
    "Review",
    "AdCampaign", "AdGroup", "AdKeyword", "ABTest",
    "Listing",
]
