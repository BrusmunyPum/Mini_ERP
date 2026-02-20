from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
import uuid

from api.app.core.database import get_db
from api.app.core.permissions import get_current_user
from api.app.models.user import User
from api.app.services.sales_service import SalesService
from api.app.schemas.sales import (
    QuoteCreate, QuoteResponse, QuoteUpdateStatus,
    OrderCreate, OrderResponse, OrderUpdateStatus
)
from api.app.schemas.response import StandardResponse
from api.app.models.company import Company
from sqlalchemy import select

router = APIRouter()

# --- HELPER ---
async def resolve_company_id(db: AsyncSession, requested_id: Optional[uuid.UUID] = None) -> uuid.UUID:
    if requested_id:
        return requested_id
    
    # Fallback to the first created company
    query = select(Company.id).order_by(Company.created_at.asc()).limit(1)
    result = await db.execute(query)
    try:
        return result.scalar_one()
    except:
        return None

# --- QUOTES ---
@router.post("/quotes", response_model=StandardResponse[QuoteResponse])
async def create_quote(
    data: QuoteCreate, 
    db: AsyncSession = Depends(get_db), 
    user: User = Depends(get_current_user)
):
    service = SalesService(db)
    # Use the company_id from the first company found
    company_id = await resolve_company_id(db)
    if not company_id: return StandardResponse(success=False, message="No company found", error_code="NO_COMPANY")
    
    quote = await service.create_quote(data, company_id, user.id)
    return StandardResponse(success=True, message="Quote created", data=quote)

@router.get("/quotes", response_model=StandardResponse[List[QuoteResponse]])
async def list_quotes(
    company_id: Optional[uuid.UUID] = None, # <--- Allow filtering
    skip: int = 0, 
    limit: int = 50, 
    db: AsyncSession = Depends(get_db)
):
    service = SalesService(db)
    target_company_id = await resolve_company_id(db, company_id)
    
    if not target_company_id: 
        return StandardResponse(success=True, message="No company found", data=[])
    
    quotes = await service.get_quotes(target_company_id, skip, limit)
    return StandardResponse(success=True, message=f"Quotes fetched for company {target_company_id}", data=quotes)

# ... (Include other Quote routes: get_quote, update_quote_status, update_quote_content, delete_quote from previous step) ...
# I am re-pasting them for completeness to ensure you have the full file structure correctly.

@router.get("/quotes/{id}", response_model=StandardResponse[QuoteResponse])
async def get_quote(id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    service = SalesService(db)
    quote = await service.get_quote(id)
    return StandardResponse(success=True, message="Quote details", data=quote)

@router.put("/quotes/{id}/status", response_model=StandardResponse[QuoteResponse])
async def update_quote_status(id: uuid.UUID, data: QuoteUpdateStatus, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    service = SalesService(db)
    quote = await service.update_status(id, data, user.id)
    return StandardResponse(success=True, message="Status updated", data=quote)

@router.put("/quotes/{id}", response_model=StandardResponse[QuoteResponse])
async def update_quote_content(id: uuid.UUID, data: QuoteCreate, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    service = SalesService(db)
    quote = await service.update_quote_content(id, data, user.id)
    return StandardResponse(success=True, message="Quote updated", data=quote)

@router.delete("/quotes/{id}", response_model=StandardResponse[None])
async def delete_quote(id: uuid.UUID, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    service = SalesService(db)
    await service.delete_quote(id, user.id)
    return StandardResponse(success=True, message="Quote deleted", data=None)

# --- ORDERS ---
@router.post("/orders", response_model=StandardResponse[OrderResponse])
async def create_order(data: OrderCreate, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    service = SalesService(db)
    company_id = await resolve_company_id(db)
    if not company_id: return StandardResponse(success=False, message="No company found", error_code="NO_COMPANY")
    
    order = await service.create_order(data, company_id, user.id)
    return StandardResponse(success=True, message="Order created", data=order)

@router.get("/orders", response_model=StandardResponse[List[OrderResponse]])
async def list_orders(
    company_id: Optional[uuid.UUID] = None, # <--- Allow filtering
    skip: int = 0, 
    limit: int = 50, 
    db: AsyncSession = Depends(get_db)
):
    service = SalesService(db)
    target_company_id = await resolve_company_id(db, company_id)
    if not target_company_id: return StandardResponse(success=True, message="No company found", data=[])
    
    orders = await service.get_orders(target_company_id, skip, limit)
    return StandardResponse(success=True, message="Orders fetched", data=orders)

@router.get("/orders/{id}", response_model=StandardResponse[OrderResponse])
async def get_order(id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    service = SalesService(db)
    order = await service.get_order(id)
    return StandardResponse(success=True, message="Order details", data=order)

@router.put("/orders/{id}", response_model=StandardResponse[OrderResponse])
async def update_order_content(
    id: uuid.UUID, 
    data: OrderCreate, 
    db: AsyncSession = Depends(get_db), 
    user: User = Depends(get_current_user)
):
    service = SalesService(db)
    order = await service.update_order_content(id, data, user.id)
    return StandardResponse(success=True, message="Order updated", data=order)

@router.put("/orders/{id}/status", response_model=StandardResponse[OrderResponse])
async def update_order_status(id: uuid.UUID, data: OrderUpdateStatus, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    service = SalesService(db)
    order = await service.update_order_status(id, data, user.id)
    return StandardResponse(success=True, message="Order status updated", data=order)

@router.delete("/orders/{id}", response_model=StandardResponse[None])
async def delete_order(
    id: uuid.UUID, 
    db: AsyncSession = Depends(get_db), 
    user: User = Depends(get_current_user)
):
    service = SalesService(db)
    await service.delete_order(id, user.id)
    return StandardResponse(success=True, message="Order deleted", data=None)