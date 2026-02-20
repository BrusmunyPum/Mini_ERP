import uuid
from datetime import datetime
from enum import Enum
from sqlalchemy import String, ForeignKey, Float, Text, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
from api.app.core.database import Base

class DeliveryStatus(str, Enum):
    DRAFT = "draft"
    PENDING_APPROVAL = "pending_approval"
    POSTED = "posted"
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

class DeliveryNote(Base):
    __tablename__ = "delivery_notes"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    company_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("companies.id"), nullable=False, index=True)
    
    sales_order_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("sales_orders.id"), nullable=True, index=True)
    
    delivery_number: Mapped[str] = mapped_column(String, index=True)
    date: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    
    # CHANGED: Use String instead of SQLAREnum
    status: Mapped[str] = mapped_column(String, default=DeliveryStatus.DRAFT.value, index=True)
    
    notes: Mapped[str] = mapped_column(Text, nullable=True)
    tracking_reference: Mapped[str] = mapped_column(String, nullable=True)
    
    created_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    sales_order: Mapped["api.app.models.sales.SalesOrder"] = relationship("SalesOrder", lazy="selectin")
    lines: Mapped[list["DeliveryLine"]] = relationship("DeliveryLine", back_populates="delivery", cascade="all, delete-orphan", lazy="selectin")
    

class DeliveryLine(Base):
    __tablename__ = "delivery_lines"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    delivery_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("delivery_notes.id"), nullable=False)
    
    item_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("items.id"), nullable=False)
    warehouse_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("warehouses.id"), nullable=False)
    
    quantity: Mapped[float] = mapped_column(Float, default=0.0)
    
    order_line_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("sales_order_lines.id"), nullable=True)

    delivery: Mapped["DeliveryNote"] = relationship("DeliveryNote", back_populates="lines")
    item: Mapped["api.app.models.inventory.Item"] = relationship("Item", lazy="selectin")
    warehouse: Mapped["api.app.models.company.Warehouse"] = relationship("Warehouse", lazy="selectin")