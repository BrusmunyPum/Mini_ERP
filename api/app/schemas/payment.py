from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
import uuid
from api.app.models.payment import PaymentMethod

class PaymentBase(BaseModel):
    customer_id: uuid.UUID
    invoice_id: Optional[uuid.UUID] = None
    date: datetime = Field(default_factory=datetime.now)
    amount: float
    method: PaymentMethod = PaymentMethod.BANK_TRANSFER
    reference: Optional[str] = None
    notes: Optional[str] = None

class PaymentCreate(PaymentBase):
    pass

class PaymentResponse(PaymentBase):
    id: uuid.UUID
    payment_number: str
    created_at: datetime
    class Config:
        from_attributes = True

# --- REPORTS ---
class AgingBucket(BaseModel):
    range: str # "Current", "1-30", "31-60", "61-90", "90+"
    amount: float
    invoice_count: int

class CustomerAgingResponse(BaseModel):
    customer_id: uuid.UUID
    customer_name: str
    total_due: float
    buckets: List[AgingBucket]