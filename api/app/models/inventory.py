import uuid
from datetime import datetime
from sqlalchemy import String, ForeignKey, Integer, Float, Text, UniqueConstraint, Enum, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
from api.app.core.database import Base
import enum


# Enums for strict typing
class ItemStatus(str, enum.Enum):
    ACTIVE = "active"
    ARCHIVED = "archived"
    DRAFT = "draft"

class MoveType(str, enum.Enum):
    INBOUND = "in"       # Receiving (Purchase)
    OUTBOUND = "out"     # Delivery (Sales)
    TRANSFER = "transfer" # Warehouse to Warehouse
    ADJUSTMENT = "adjust" # Stock Count correction

class Category(Base):
    __tablename__ = "categories"
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String, index=True)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    parent_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("categories.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    
    items: Mapped[list["Item"]] = relationship("Item", back_populates="category")
    children: Mapped[list["Category"]] = relationship("Category", lazy="selectin")

class Item(Base):
    __tablename__ = "items"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    company_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("companies.id"), nullable=False, index=True)
    
    sku: Mapped[str] = mapped_column(String, index=True)
    barcode: Mapped[str] = mapped_column(String, index=True, nullable=True) # Step 2.7
    name: Mapped[str] = mapped_column(String, index=True)
    
    category_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("categories.id"), nullable=True)
    unit_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("units.id"), nullable=True)
    tax_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("taxes.id"), nullable=True)

    item_type_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("item_types.id"), nullable=True)
    status: Mapped[ItemStatus] = mapped_column(Enum(ItemStatus), default=ItemStatus.ACTIVE) # Step 2.7
    
    price: Mapped[float] = mapped_column(Float, default=0.0)
    cost: Mapped[float] = mapped_column(Float, default=0.0)
    
    reorder_level: Mapped[int] = mapped_column(Integer, default=10) # Step 2.10
    image_path: Mapped[str] = mapped_column(String, nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    # Constraints: SKU and Barcode must be unique per Company
    __table_args__ = (
        UniqueConstraint('company_id', 'sku', name='uix_company_sku'),
        UniqueConstraint('company_id', 'barcode', name='uix_company_barcode'),
    )

    category: Mapped["Category"] = relationship("Category", back_populates="items", lazy="selectin")
    company: Mapped["api.app.models.company.Company"] = relationship("Company", lazy="selectin")
    unit: Mapped["api.app.models.master.Unit"] = relationship("Unit", lazy="selectin")
    tax: Mapped["api.app.models.master.Tax"] = relationship("Tax", lazy="selectin")
    item_type: Mapped["api.app.models.master.ItemType"] = relationship("ItemType", lazy="selectin")

# --- LEDGER MODELS (Step 2.8) ---

class StockMove(Base):
    __tablename__ = "stock_moves"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    company_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("companies.id"), nullable=False, index=True)
    
    reference: Mapped[str] = mapped_column(String, index=True) # e.g. "RECEIPT-001"
    move_type: Mapped[MoveType] = mapped_column(Enum(MoveType), index=True)
    date: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    
    notes: Mapped[str] = mapped_column(Text, nullable=True)
    created_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), nullable=True)
    
    # A move contains many lines (e.g. Receive 5 Apples, 10 Oranges)
    lines: Mapped[list["StockMoveLine"]] = relationship("StockMoveLine", back_populates="move", cascade="all, delete-orphan", lazy="selectin")

class StockMoveLine(Base):
    __tablename__ = "stock_move_lines"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    move_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("stock_moves.id"), nullable=False)
    product_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("items.id"), nullable=False)
    warehouse_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("warehouses.id"), nullable=False)
    
    quantity: Mapped[float] = mapped_column(Float, nullable=False) # Positive = Add, Negative = Remove
    
    move: Mapped["StockMove"] = relationship("StockMove", back_populates="lines")
    product: Mapped["Item"] = relationship("Item", lazy="selectin")
    warehouse: Mapped["api.app.models.company.Warehouse"] = relationship("Warehouse", lazy="selectin")
    
    # --- FIX: Add these properties for Pydantic ---
    @property
    def product_name(self) -> str | None:
        return self.product.name if self.product else None

    @property
    def warehouse_name(self) -> str | None:
        return self.warehouse.name if self.warehouse else None