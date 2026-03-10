# app/models/product.py
from sqlalchemy import Column, String, Float, Integer, Boolean, DateTime, JSON, Text, ForeignKey, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base
from datetime import datetime
import uuid
import enum


class ProductStatus(str, enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    DISCONTINUED = "discontinued"
    PENDING = "pending"


class Product(Base):
    __tablename__ = "products"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    asin = Column(String(20), unique=True, index=True, nullable=True)
    sku = Column(String(100), index=True, nullable=True)
    title = Column(String(500), nullable=False)
    category = Column(String(200), index=True)
    subcategory = Column(String(200))
    brand = Column(String(200))
    description = Column(Text)
    keywords = Column(JSON, default=list)      # list of str
    images = Column(JSON, default=list)        # list of URLs
    price = Column(Float)
    cost = Column(Float)
    currency = Column(String(10), default="USD")
    weight = Column(Float)  # kg
    dimensions = Column(JSON)                  # {l, w, h} cm
    platform = Column(String(50), default="amazon")
    marketplace = Column(String(10), default="US")
    status = Column(Enum(ProductStatus), default=ProductStatus.ACTIVE)
    score = Column(Float, default=0.0)         # 0-100 composite score
    score_details = Column(JSON)               # breakdown by dimension
    tags = Column(JSON, default=list)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # relationships
    sales_history = relationship("SalesHistory", back_populates="product", cascade="all, delete-orphan")
    inventory = relationship("Inventory", back_populates="product", uselist=False, cascade="all, delete-orphan")
    competitors = relationship("Competitor", back_populates="product", cascade="all, delete-orphan")
    reviews = relationship("Review", back_populates="product", cascade="all, delete-orphan")
    listings = relationship("Listing", back_populates="product", cascade="all, delete-orphan")
    ad_campaigns = relationship("AdCampaign", back_populates="product", cascade="all, delete-orphan")


class SalesHistory(Base):
    __tablename__ = "sales_history"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=False, index=True)
    date = Column(DateTime, nullable=False, index=True)
    units_sold = Column(Integer, default=0)
    revenue = Column(Float, default=0.0)
    returns = Column(Integer, default=0)
    sessions = Column(Integer, default=0)
    conversion_rate = Column(Float, default=0.0)
    buy_box_percentage = Column(Float, default=0.0)
    rank = Column(Integer)                    # BSR rank
    created_at = Column(DateTime, default=datetime.utcnow)

    product = relationship("Product", back_populates="sales_history")


class MarketTrend(Base):
    __tablename__ = "market_trends"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    keyword = Column(String(200), index=True)
    category = Column(String(200), index=True)
    search_volume = Column(Integer, default=0)
    trend_score = Column(Float, default=0.0)   # Google Trends 0-100
    growth_rate = Column(Float, default=0.0)   # MoM %
    seasonal_factor = Column(Float, default=1.0)
    source = Column(String(50), default="google_trends")
    region = Column(String(10), default="US")
    date = Column(DateTime, nullable=False, index=True)
    raw_data = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
