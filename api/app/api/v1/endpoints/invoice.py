from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
import uuid

from api.app.core.database import get_db
from api.app.core.permissions import get_current_user
from api.app.models.user import User
from api.app.services.invoice_service import InvoiceService
from api.app.schemas.invoice import InvoiceCreate, InvoiceResponse, InvoiceUpdateStatus
from api.app.schemas.response import StandardResponse
from api.app.models.company import Company
from sqlalchemy import select

router = APIRouter()

async def get_default_company_id(db: AsyncSession) -> uuid.UUID:
    query = select(Company.id).order_by(Company.created_at.asc()).limit(1)
    result = await db.execute(query)
    try: return result.scalar_one()
    except: return None

@router.post("/", response_model=StandardResponse[InvoiceResponse])
async def create_invoice(data: InvoiceCreate, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    service = InvoiceService(db)
    company_id = await get_default_company_id(db)
    if not company_id: return StandardResponse(success=False, message="No company found", error_code="NO_COMPANY")
    
    invoice = await service.create_invoice(data, company_id, user.id)
    return StandardResponse(success=True, message="Invoice created", data=invoice)

# --- NEW: Create from Delivery ---
@router.post("/from-delivery/{delivery_id}", response_model=StandardResponse[InvoiceResponse])
async def create_invoice_from_delivery(
    delivery_id: uuid.UUID, 
    db: AsyncSession = Depends(get_db), 
    user: User = Depends(get_current_user)
):
    service = InvoiceService(db)
    invoice = await service.create_from_delivery(delivery_id, user.id)
    return StandardResponse(success=True, message="Invoice generated from Delivery", data=invoice)

@router.get("/", response_model=StandardResponse[List[InvoiceResponse]])
async def list_invoices(skip: int = 0, limit: int = 50, db: AsyncSession = Depends(get_db)):
    service = InvoiceService(db)
    company_id = await get_default_company_id(db)
    if not company_id: return StandardResponse(success=True, message="No company found", data=[])
    
    invoices = await service.get_invoices(company_id, skip, limit)
    return StandardResponse(success=True, message="Invoices fetched", data=invoices)

@router.get("/{id}", response_model=StandardResponse[InvoiceResponse])
async def get_invoice(id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    service = InvoiceService(db)
    inv = await service.get_invoice(id)
    return StandardResponse(success=True, message="Invoice details", data=inv)

@router.put("/{id}/status", response_model=StandardResponse[InvoiceResponse])
async def update_invoice_status(id: uuid.UUID, data: InvoiceUpdateStatus, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    service = InvoiceService(db)
    inv = await service.update_status(id, data, user.id)
    return StandardResponse(success=True, message="Status updated", data=inv)

@router.delete("/{id}", response_model=StandardResponse[None])
async def delete_invoice(id: uuid.UUID, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    service = InvoiceService(db)
    await service.delete_invoice(id, user.id)
    return StandardResponse(success=True, message="Invoice deleted", data=None)