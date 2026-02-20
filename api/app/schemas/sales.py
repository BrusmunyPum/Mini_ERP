from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
import uuid
from api.app.models.sales import QuoteStatus, OrderStatus

# --- LINE ITEMS (Shared Base) ---
class QuoteLineBase(BaseModel):
    item_id: uuid.UUID
    quantity: float = 1.0
    description: Optional[str] = None
    unit_price: Optional[float] = None 
    tax_id: Optional[uuid.UUID] = None
    discount: float = 0.0

class QuoteLineResponse(QuoteLineBase):
    id: uuid.UUID
    subtotal: float
    tax_amount: float
    total: float
    item_name: Optional[str] = None
    class Config:
        from_attributes = True

# --- QUOTE ---
class QuoteBase(BaseModel):
    customer_id: uuid.UUID
    date: datetime = Field(default_factory=datetime.now)
    valid_until: Optional[datetime] = None
    notes: Optional[str] = None

class QuoteCreate(QuoteBase):
    lines: List[QuoteLineBase]

class QuoteUpdateStatus(BaseModel):
    status: QuoteStatus

class QuoteResponse(QuoteBase):
    id: uuid.UUID
    quote_number: str
    status: QuoteStatus
    subtotal: float
    tax_total: float
    discount_total: float
    grand_total: float
    created_at: datetime
    lines: List[QuoteLineResponse]
    customer_name: Optional[str] = None
    class Config:
        from_attributes = True

# --- ORDER ---
class OrderBase(BaseModel):
    customer_id: uuid.UUID
    date: datetime = Field(default_factory=datetime.now)
    delivery_date: Optional[datetime] = None
    notes: Optional[str] = None
    quote_id: Optional[uuid.UUID] = None # Optional: link back

class OrderCreate(OrderBase):
    lines: List[QuoteLineBase]

class OrderUpdateStatus(BaseModel):
    status: OrderStatus

class OrderLineResponse(QuoteLineResponse):
    pass

class OrderResponse(OrderBase):
    id: uuid.UUID
    order_number: str
    status: OrderStatus
    subtotal: float
    tax_total: float
    discount_total: float
    grand_total: float
    created_at: datetime
    lines: List[OrderLineResponse]
    customer_name: Optional[str] = None
    class Config:
        from_attributes = True