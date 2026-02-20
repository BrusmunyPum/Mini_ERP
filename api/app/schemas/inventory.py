from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
import uuid
from enum import Enum
from api.app.schemas.master import MasterResponse

class ItemStatus(str, Enum):
    ACTIVE = "active"
    ARCHIVED = "archived"
    DRAFT = "draft"

class MoveType(str, Enum):
    INBOUND = "in"
    OUTBOUND = "out"
    TRANSFER = "transfer"
    ADJUSTMENT = "adjust"

# --- CATEGORY ---
class CategoryBase(BaseModel):
    name: str
    description: Optional[str] = None
    parent_id: Optional[uuid.UUID] = None

class CategoryCreate(CategoryBase):
    pass

class CategoryResponse(CategoryBase):
    id: uuid.UUID
    created_at: datetime
    class Config:
        from_attributes = True

# --- ITEM ---
class ItemBase(BaseModel):
    sku: str
    barcode: Optional[str] = None
    name: str
    
    # Changed from type string to item_type_id UUID
    item_type_id: Optional[uuid.UUID] = None 
    image_path: Optional[str] = None
    
    price: float = 0.0
    cost: float = 0.0
    reorder_level: int = 10
    status: ItemStatus = ItemStatus.ACTIVE
    
    category_id: Optional[uuid.UUID] = None
    unit_id: Optional[uuid.UUID] = None
    tax_id: Optional[uuid.UUID] = None

class ItemCreate(ItemBase):
    pass

class ItemResponse(ItemBase):
    id: uuid.UUID
    company_id: uuid.UUID
    created_at: datetime
    
    category: Optional[CategoryResponse] = None
    # Add item_type details to response
    item_type: Optional[MasterResponse] = None
    
    class Config:
        from_attributes = True

# --- STOCK LEDGER ---
class MoveLineCreate(BaseModel):
    product_id: uuid.UUID
    warehouse_id: uuid.UUID
    quantity: float

class StockMoveCreate(BaseModel):
    reference: str
    move_type: MoveType
    date: datetime = Field(default_factory=datetime.now)
    notes: Optional[str] = None
    lines: List[MoveLineCreate]

class StockMoveLineResponse(BaseModel):
    id: uuid.UUID
    product_id: uuid.UUID
    warehouse_id: uuid.UUID
    quantity: float
    product_name: Optional[str] = None 
    warehouse_name: Optional[str] = None 
    class Config:
        from_attributes = True

class StockMoveResponse(BaseModel):
    id: uuid.UUID
    reference: str
    move_type: MoveType
    date: datetime
    lines: List[StockMoveLineResponse]
    class Config:
        from_attributes = True

# --- REPORTS ---
class StockReportItem(BaseModel):
    product_id: uuid.UUID
    product_name: str
    sku: str
    warehouse_id: uuid.UUID
    warehouse_name: str
    on_hand: float
    reorder_level: int
    status: str