from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, Numeric
from sqlalchemy.sql import func
from .db import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String(64), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(32), nullable=False, default="member")  # member|quartermaster|admin
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Item(Base):
    """
    Single table for now:
    - Durable items: is_consumable=False, quantity usually 1, unit can be None
    - Consumables: is_consumable=True, quantity can be >0, unit required
    """
    __tablename__ = "items"
    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False, index=True)
    category = Column(String(120), nullable=True, index=True)
    is_consumable = Column(Boolean, nullable=False, default=False)
    unit = Column(String(32), nullable=True)  # pcs, m, l, rolls ...
    quantity = Column(Numeric(12, 3), nullable=True)  # supports consumables
    condition = Column(String(32), nullable=False, default="good")  # good|needs_repair|out_of_service
    location = Column(String(200), nullable=True)
    barcode = Column(String(128), nullable=True, unique=True, index=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
