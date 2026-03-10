# app/models/inventory.py
from sqlalchemy import Column, String, Float, Integer, Boolean, DateTime, JSON, ForeignKey, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base
from datetime import datetime
import uuid
import enum


class InventoryStatus(str, enum.Enum):
    NORMAL = "normal"
    LOW = "low"
    CRITICAL = "critical"
    OUT_OF_STOCK = "out_of_stock"
    OVERSTOCK = "overstock"


class Inventory(Base):
    __tablename__ = "inventory"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=False, unique=True, index=True)
    current_stock = Column(Integer, default=0)
    reserved_stock = Column(Integer, default=0)     # reserved for pending orders
    inbound_stock = Column(Integer, default=0)      # en route to warehouse
    warehouse_location = Column(String(200))
    fulfillment_center = Column(String(100))        # e.g. FBA warehouse code
    reorder_point = Column(Integer, default=0)      # trigger reorder when <= this
    reorder_quantity = Column(Integer, default=0)   # how many to reorder
    safety_stock = Column(Integer, default=0)
    lead_time_days = Column(Integer, default=30)    # supplier lead time
    status = Column(String(20), default=InventoryStatus.NORMAL)
    days_of_stock = Column(Float, default=0.0)     # estimated days remaining
    turnover_days = Column(Float, default=0.0)     # inventory turnover days
    last_restock_date = Column(DateTime)
    next_restock_date = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    product = relationship("Product", back_populates="inventory")
    restock_alerts = relationship("RestockAlert", back_populates="inventory", cascade="all, delete-orphan")


class RestockAlert(Base):
    __tablename__ = "restock_alerts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    inventory_id = Column(UUID(as_uuid=True), ForeignKey("inventory.id"), nullable=False, index=True)
    alert_type = Column(String(50))         # "low_stock" | "out_of_stock" | "overstock"
    current_stock = Column(Integer)
    predicted_stockout_date = Column(DateTime)
    recommended_order_qty = Column(Integer)
    urgency = Column(String(20))            # "high" | "medium" | "low"
    is_resolved = Column(Boolean, default=False)
    resolved_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)

    inventory = relationship("Inventory", back_populates="restock_alerts")
