from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
import uuid
from api.app.models.delivery import DeliveryStatus

class DeliveryLineBase(BaseModel):
    item_id: uuid.UUID
    warehouse_id: uuid.UUID
    quantity: float
    order_line_id: Optional[uuid.UUID] = None

class DeliveryLineResponse(DeliveryLineBase):
    id: uuid.UUID
    item_name: Optional[str] = None
    warehouse_name: Optional[str] = None
    class Config:
        from_attributes = True

class DeliveryBase(BaseModel):
    sales_order_id: Optional[uuid.UUID] = None
    date: datetime = Field(default_factory=datetime.now)
    notes: Optional[str] = None
    tracking_reference: Optional[str] = None

class DeliveryCreate(DeliveryBase):
    lines: List[DeliveryLineBase]

class DeliveryResponse(DeliveryBase):
    id: uuid.UUID
    delivery_number: str
    status: DeliveryStatus
    created_at: datetime
    lines: List[DeliveryLineResponse]
    class Config:
        from_attributes = True