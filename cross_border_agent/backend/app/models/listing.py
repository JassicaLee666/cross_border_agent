# app/models/listing.py
from sqlalchemy import Column, String, Float, Integer, Boolean, DateTime, JSON, ForeignKey, Text, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base
from datetime import datetime
import uuid
import enum


class ListingLanguage(str, enum.Enum):
    EN = "en"
    ES = "es"
    DE = "de"
    FR = "fr"
    JA = "ja"
    ZH = "zh"
    IT = "it"
    PT = "pt"


class Listing(Base):
    __tablename__ = "listings"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=False, index=True)
    language = Column(Enum(ListingLanguage), default=ListingLanguage.EN)
    marketplace = Column(String(10), default="US")
    title = Column(String(500))
    bullet_points = Column(JSON, default=list)     # list of 5 bullet points
    description = Column(Text)
    search_terms = Column(JSON, default=list)      # backend keywords
    target_audience = Column(String(500))

    # SEO metrics
    primary_keyword = Column(String(200))
    secondary_keywords = Column(JSON, default=list)
    keyword_density = Column(Float)
    title_score = Column(Float)                    # 0-100
    readability_score = Column(Float)
    seo_score = Column(Float)                      # 0-100
    overall_quality_score = Column(Float)

    # A/B testing fields
    is_variant = Column(Boolean, default=False)
    variant_of = Column(UUID(as_uuid=True), nullable=True)

    is_active = Column(Boolean, default=True)
    published_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    product = relationship("Product", back_populates="listings")
