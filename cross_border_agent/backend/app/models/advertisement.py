# app/models/advertisement.py
from sqlalchemy import Column, String, Float, Integer, Boolean, DateTime, JSON, ForeignKey, Enum, Text
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base
from datetime import datetime
import uuid
import enum


class CampaignStatus(str, enum.Enum):
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    DRAFT = "draft"


class BidStrategy(str, enum.Enum):
    MANUAL = "manual"
    AUTO = "auto"
    PID = "pid_controller"      # our custom PID-based bidder
    ML = "ml_optimizer"


class AdCampaign(Base):
    __tablename__ = "ad_campaigns"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=False, index=True)
    platform_campaign_id = Column(String(100))
    name = Column(String(300))
    platform = Column(String(50))               # "amazon" | "google" | "facebook"
    campaign_type = Column(String(50))          # "sponsored_product" | "sponsored_brand" | "display"
    status = Column(Enum(CampaignStatus), default=CampaignStatus.DRAFT)
    bid_strategy = Column(Enum(BidStrategy), default=BidStrategy.MANUAL)
    daily_budget = Column(Float)
    total_budget = Column(Float)
    target_acos = Column(Float)                 # Target ACoS %
    actual_acos = Column(Float)                 # Current actual ACoS %
    target_roas = Column(Float)
    actual_roas = Column(Float)
    impressions = Column(Integer, default=0)
    clicks = Column(Integer, default=0)
    ctr = Column(Float, default=0.0)
    cpc = Column(Float, default=0.0)            # Cost per click
    spend = Column(Float, default=0.0)
    sales = Column(Float, default=0.0)
    orders = Column(Integer, default=0)
    conversion_rate = Column(Float, default=0.0)
    start_date = Column(DateTime)
    end_date = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    product = relationship("Product", back_populates="ad_campaigns")
    ad_groups = relationship("AdGroup", back_populates="campaign", cascade="all, delete-orphan")


class AdGroup(Base):
    __tablename__ = "ad_groups"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    campaign_id = Column(UUID(as_uuid=True), ForeignKey("ad_campaigns.id"), nullable=False, index=True)
    platform_group_id = Column(String(100))
    name = Column(String(300))
    default_bid = Column(Float)
    status = Column(String(20), default="active")
    created_at = Column(DateTime, default=datetime.utcnow)

    campaign = relationship("AdCampaign", back_populates="ad_groups")
    keywords = relationship("AdKeyword", back_populates="ad_group", cascade="all, delete-orphan")


class AdKeyword(Base):
    __tablename__ = "ad_keywords"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ad_group_id = Column(UUID(as_uuid=True), ForeignKey("ad_groups.id"), nullable=False, index=True)
    keyword = Column(String(500), index=True)
    match_type = Column(String(20))             # "broad" | "phrase" | "exact"
    bid = Column(Float)
    suggested_bid = Column(Float)
    impressions = Column(Integer, default=0)
    clicks = Column(Integer, default=0)
    spend = Column(Float, default=0.0)
    sales = Column(Float, default=0.0)
    orders = Column(Integer, default=0)
    acos = Column(Float, default=0.0)
    is_negative = Column(Boolean, default=False)
    quality_score = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    ad_group = relationship("AdGroup", back_populates="keywords")


class ABTest(Base):
    __tablename__ = "ab_tests"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=True, index=True)
    test_name = Column(String(300))
    test_type = Column(String(50))          # "title" | "image" | "ad_copy" | "price"
    variant_a = Column(JSON)               # {content: ..., metrics: {...}}
    variant_b = Column(JSON)
    winner = Column(String(5))             # "A" | "B" | None
    confidence_level = Column(Float)
    status = Column(String(20), default="running")
    start_date = Column(DateTime, default=datetime.utcnow)
    end_date = Column(DateTime)
    result_summary = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
