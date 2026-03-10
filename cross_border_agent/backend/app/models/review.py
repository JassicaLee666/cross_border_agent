# app/models/review.py
from sqlalchemy import Column, String, Float, Integer, Boolean, DateTime, JSON, ForeignKey, Text, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base
from datetime import datetime
import uuid
import enum


class SentimentLabel(str, enum.Enum):
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"


class Review(Base):
    __tablename__ = "reviews"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=False, index=True)
    platform_review_id = Column(String(100), unique=True)  # Amazon review ID
    reviewer_name = Column(String(200))
    reviewer_id = Column(String(100))
    rating = Column(Float)                          # 1.0 – 5.0
    title = Column(String(500))
    body = Column(Text)
    verified_purchase = Column(Boolean, default=False)
    helpful_votes = Column(Integer, default=0)
    total_votes = Column(Integer, default=0)
    sentiment = Column(Enum(SentimentLabel))
    sentiment_score = Column(Float)                 # -1 to +1
    key_issues = Column(JSON, default=list)         # ["packaging", "quality", ...]
    key_positives = Column(JSON, default=list)
    ai_reply = Column(Text)
    ai_reply_generated_at = Column(DateTime)
    is_replied = Column(Boolean, default=False)
    replied_at = Column(DateTime)
    platform = Column(String(50), default="amazon")
    marketplace = Column(String(10), default="US")
    review_date = Column(DateTime, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    product = relationship("Product", back_populates="reviews")
