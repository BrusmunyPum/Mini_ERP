import uuid
from datetime import datetime
from enum import Enum
from sqlalchemy import String, ForeignKey, Float, Text, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
from api.app.core.database import Base

class QuoteStatus(str, Enum):
    DRAFT = "draft"
    SENT = "sent"
    APPROVED = "approved"
    REJECTED = "rejected"
    CONVERTED = "converted"

class OrderStatus(str, Enum):
    DRAFT = "draft"
    PENDING_APPROVAL = "pending_approval" # LOWERCASE
    CONFIRMED = "confirmed"
    FULFILLED = "fulfilled"
    CANCELLED = "cancelled"
    REJECTED = "rejected"
    
    @classmethod
    def _missing_(cls, value):
        if isinstance(value, str):
            value = value.lower()
            for member in cls:
                if member.value == value:
                    return member
        return None

class SalesQuote(Base):
    __tablename__ = "sales_quotes"
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    company_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("companies.id"), nullable=False, index=True)
    customer_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("customers.id"), nullable=False, index=True)
    quote_number: Mapped[str] = mapped_column(String, index=True)
    date: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    valid_until: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str] = mapped_column(String, default=QuoteStatus.DRAFT.value, index=True)
    subtotal: Mapped[float] = mapped_column(Float, default=0.0)
    tax_total: Mapped[float] = mapped_column(Float, default=0.0)
    discount_total: Mapped[float] = mapped_column(Float, default=0.0)
    grand_total: Mapped[float] = mapped_column(Float, default=0.0)
    notes: Mapped[str] = mapped_column(Text, nullable=True)
    created_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    customer: Mapped["api.app.models.customer.Customer"] = relationship("Customer", lazy="selectin")
    lines: Mapped[list["SalesQuoteLine"]] = relationship("SalesQuoteLine", back_populates="quote", cascade="all, delete-orphan", lazy="selectin")
    
    @property
    def customer_name(self) -> str | None:
        return self.customer.name if self.customer else None

class SalesQuoteLine(Base):
    __tablename__ = "sales_quote_lines"
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    quote_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("sales_quotes.id"), nullable=False)
    item_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("items.id"), nullable=False)
    tax_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("taxes.id"), nullable=True)
    description: Mapped[str] = mapped_column(String, nullable=True)
    quantity: Mapped[float] = mapped_column(Float, default=1.0)
    unit_price: Mapped[float] = mapped_column(Float, default=0.0)
    discount: Mapped[float] = mapped_column(Float, default=0.0)
    subtotal: Mapped[float] = mapped_column(Float, default=0.0)
    tax_amount: Mapped[float] = mapped_column(Float, default=0.0)
    total: Mapped[float] = mapped_column(Float, default=0.0)

    quote: Mapped["SalesQuote"] = relationship("SalesQuote", back_populates="lines")
    item: Mapped["api.app.models.inventory.Item"] = relationship("Item", lazy="selectin")
    tax: Mapped["api.app.models.master.Tax"] = relationship("Tax", lazy="selectin")
    
    @property
    def item_name(self) -> str | None:
        return self.item.name if self.item else None

class SalesOrder(Base):
    __tablename__ = "sales_orders"
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    company_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("companies.id"), nullable=False, index=True)
    customer_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("customers.id"), nullable=False, index=True)
    order_number: Mapped[str] = mapped_column(String, index=True)
    quote_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("sales_quotes.id"), nullable=True)
    date: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    delivery_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str] = mapped_column(String, default=OrderStatus.DRAFT.value, index=True)
    subtotal: Mapped[float] = mapped_column(Float, default=0.0)
    tax_total: Mapped[float] = mapped_column(Float, default=0.0)
    discount_total: Mapped[float] = mapped_column(Float, default=0.0)
    grand_total: Mapped[float] = mapped_column(Float, default=0.0)
    notes: Mapped[str] = mapped_column(Text, nullable=True)
    created_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    customer: Mapped["api.app.models.customer.Customer"] = relationship("Customer", lazy="selectin")
    quote: Mapped["SalesQuote"] = relationship("SalesQuote", lazy="selectin")
    lines: Mapped[list["SalesOrderLine"]] = relationship("SalesOrderLine", back_populates="order", cascade="all, delete-orphan", lazy="selectin")
    
    @property
    def customer_name(self) -> str | None:
        return self.customer.name if self.customer else None

class SalesOrderLine(Base):
    __tablename__ = "sales_order_lines"
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    order_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("sales_orders.id"), nullable=False)
    item_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("items.id"), nullable=False)
    tax_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("taxes.id"), nullable=True)
    description: Mapped[str] = mapped_column(String, nullable=True)
    quantity: Mapped[float] = mapped_column(Float, default=1.0)
    unit_price: Mapped[float] = mapped_column(Float, default=0.0)
    discount: Mapped[float] = mapped_column(Float, default=0.0)
    subtotal: Mapped[float] = mapped_column(Float, default=0.0)
    tax_amount: Mapped[float] = mapped_column(Float, default=0.0)
    total: Mapped[float] = mapped_column(Float, default=0.0)

    order: Mapped["SalesOrder"] = relationship("SalesOrder", back_populates="lines")
    item: Mapped["api.app.models.inventory.Item"] = relationship("Item", lazy="selectin")
    tax: Mapped["api.app.models.master.Tax"] = relationship("Tax", lazy="selectin")
    
    @property
    def item_name(self) -> str | None:
        return self.item.name if self.item else None