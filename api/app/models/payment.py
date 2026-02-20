import uuid
from datetime import datetime
from enum import Enum
from sqlalchemy import String, ForeignKey, Float, Text, DateTime, Enum as SQLAREnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
from api.app.core.database import Base

class PaymentMethod(str, Enum):
    CASH = "cash"
    BANK_TRANSFER = "bank_transfer"
    CHECK = "check"
    CREDIT_CARD = "credit_card"
    OTHER = "other"

class Payment(Base):
    __tablename__ = "payments"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    company_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("companies.id"), nullable=False, index=True)
    customer_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("customers.id"), nullable=False, index=True)
    
    # Link to Invoice (1 Payment -> 1 Invoice for MVP simplicity)
    invoice_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("sales_invoices.id"), nullable=True, index=True)
    
    payment_number: Mapped[str] = mapped_column(String, index=True) # SEQ: PAY-001
    date: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    amount: Mapped[float] = mapped_column(Float, default=0.0)
    method: Mapped[PaymentMethod] = mapped_column(SQLAREnum(PaymentMethod), default=PaymentMethod.BANK_TRANSFER)
    reference: Mapped[str] = mapped_column(String, nullable=True) # External Ref (Check #)
    notes: Mapped[str] = mapped_column(Text, nullable=True)
    
    created_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    customer: Mapped["api.app.models.customer.Customer"] = relationship("Customer", lazy="selectin")
    invoice: Mapped["api.app.models.invoice.SalesInvoice"] = relationship("SalesInvoice", lazy="selectin")