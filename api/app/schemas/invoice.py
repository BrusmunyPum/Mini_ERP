from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
import uuid
from api.app.models.invoice import InvoiceStatus

class InvoiceLineBase(BaseModel):
    item_id: uuid.UUID
    quantity: float
    unit_price: Optional[float] = None
    tax_id: Optional[uuid.UUID] = None
    discount: float = 0.0
    description: Optional[str] = None

class InvoiceLineResponse(InvoiceLineBase):
    id: uuid.UUID
    subtotal: float
    tax_amount: float
    total: float
    item_name: Optional[str] = None
    class Config:
        from_attributes = True

class InvoiceBase(BaseModel):
    customer_id: uuid.UUID
    sales_order_id: Optional[uuid.UUID] = None
    delivery_id: Optional[uuid.UUID] = None # New Field
    date: datetime = Field(default_factory=datetime.now)
    due_date: Optional[datetime] = None
    notes: Optional[str] = None

class InvoiceCreate(InvoiceBase):
    lines: List[InvoiceLineBase]

class InvoiceUpdateStatus(BaseModel):
    status: InvoiceStatus

class InvoiceResponse(InvoiceBase):
    id: uuid.UUID
    invoice_number: str
    status: InvoiceStatus
    subtotal: float
    tax_total: float
    grand_total: float
    amount_paid: float
    created_at: datetime
    lines: List[InvoiceLineResponse]
    customer_name: Optional[str] = None
    class Config:
        from_attributes = True