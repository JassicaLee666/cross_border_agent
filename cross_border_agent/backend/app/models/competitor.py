# app/models/competitor.py
from sqlalchemy import Column, String, Float, Integer, DateTime, JSON, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base
from datetime import datetime
import uuid


class Competitor(Base):
    __tablename__ = "competitors"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=False, index=True)
    asin = Column(String(20), index=True)
    title = Column(String(500))
    brand = Column(String(200))
    seller = Column(String(200))
    price = Column(Float)
    bsr_rank = Column(Integer)
    rating = Column(Float)
    review_count = Column(Integer)
    monthly_sales = Column(Integer)
    monthly_revenue = Column(Float)
    fulfillment = Column(String(20), default="FBA")   # FBA / FBM
    listing_quality = Column(Float)                   # 0-100
    ad_spend_estimate = Column(Float)
    ad_keywords = Column(JSON, default=list)
    platform = Column(String(50), default="amazon")
    marketplace = Column(String(10), default="US")
    images = Column(JSON, default=list)
    bullet_points = Column(JSON, default=list)
    last_crawled = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    product = relationship("Product", back_populates="competitors")


class PriceHistory(Base):
    __tablename__ = "price_history"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    asin = Column(String(20), index=True)
    price = Column(Float)
    currency = Column(String(10), default="USD")
    platform = Column(String(50))
    marketplace = Column(String(10))
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
