# app/models/supplier.py
from sqlalchemy import Column, String, Float, Integer, Boolean, DateTime, JSON, Enum
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base
from datetime import datetime
import uuid
import enum


class SupplierTier(str, enum.Enum):
    GOLD = "gold"
    SILVER = "silver"
    BRONZE = "bronze"
    BLACKLISTED = "blacklisted"


class Supplier(Base):
    __tablename__ = "suppliers"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(300), nullable=False, index=True)
    platform = Column(String(50))           # "1688" | "alibaba" | "custom"
    platform_url = Column(String(500))
    contact_name = Column(String(200))
    contact_email = Column(String(200))
    contact_phone = Column(String(50))
    country = Column(String(100), default="China")
    city = Column(String(100))
    address = Column(String(500))

    # Performance metrics
    price_score = Column(Float, default=0.0)        # 0-100
    quality_score = Column(Float, default=0.0)      # 0-100
    delivery_score = Column(Float, default=0.0)     # 0-100
    service_score = Column(Float, default=0.0)      # 0-100
    overall_score = Column(Float, default=0.0)      # weighted composite

    # Terms
    moq = Column(Integer, default=0)                # Minimum Order Quantity
    lead_time_days = Column(Integer, default=30)
    payment_terms = Column(String(200))             # e.g. "30% deposit, 70% before shipment"
    accepted_currencies = Column(JSON, default=list)
    certifications = Column(JSON, default=list)     # ISO, CE, RoHS...
    product_categories = Column(JSON, default=list)

    tier = Column(Enum(SupplierTier), default=SupplierTier.BRONZE)
    is_verified = Column(Boolean, default=False)
    total_orders = Column(Integer, default=0)
    total_spend = Column(Float, default=0.0)
    notes = Column(String(2000))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class LogisticsRoute(Base):
    __tablename__ = "logistics_routes"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    origin_country = Column(String(100), default="China")
    destination_country = Column(String(100), default="US")
    mode = Column(String(50))               # "sea" | "air" | "rail" | "express"
    carrier = Column(String(200))
    cost_per_kg = Column(Float)
    cost_per_cbm = Column(Float)
    min_weight_kg = Column(Float, default=0.0)
    max_weight_kg = Column(Float)
    transit_days_min = Column(Integer)
    transit_days_max = Column(Integer)
    includes_customs = Column(Boolean, default=False)
    includes_last_mile = Column(Boolean, default=False)
    surcharges = Column(JSON, default=dict)  # {fuel: %, peak: %}
    valid_from = Column(DateTime)
    valid_until = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
