from pydantic import BaseModel
from typing import List, Optional
from datetime import date, datetime
import uuid

# --- SALES OVER TIME ---
class SalesDataPoint(BaseModel):
    date: date
    total_sales: float
    order_count: int

class SalesTrendResponse(BaseModel):
    data: List[SalesDataPoint]
    total_revenue: float
    total_orders: int

# --- TOP PRODUCTS ---
class TopProductItem(BaseModel):
    product_name: str
    sku: str
    total_sold: float
    revenue: float

# --- KPI SUMMARY ---
class KPIResponse(BaseModel):
    total_revenue: float
    total_orders: int
    pending_approvals: int
    low_stock_items: int

# --- NEW: INVENTORY REPORTS ---

class StockMoveReportItem(BaseModel):
    id: uuid.UUID
    date: datetime
    reference: str
    move_type: str
    product_name: str
    sku: str
    warehouse_name: str
    quantity: float
    class Config:
        from_attributes = True

class ValuationReportItem(BaseModel):
    product_id: uuid.UUID
    product_name: str
    sku: str
    warehouse_name: Optional[str] = "All"
    quantity_on_hand: float
    unit_cost: float
    total_value: float # Qty * Cost