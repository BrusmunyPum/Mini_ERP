from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
import uuid

from api.app.core.database import get_db
from api.app.core.permissions import get_current_user
from api.app.models.user import User
from api.app.services.payment_service import PaymentService
from api.app.schemas.payment import PaymentCreate, PaymentResponse, CustomerAgingResponse
from api.app.schemas.response import StandardResponse
from api.app.models.company import Company
from sqlalchemy import select

router = APIRouter()

async def get_default_company_id(db: AsyncSession) -> uuid.UUID:
    query = select(Company.id).order_by(Company.created_at.asc()).limit(1)
    result = await db.execute(query)
    try: return result.scalar_one()
    except: return None

@router.post("/", response_model=StandardResponse[PaymentResponse])
async def create_payment(
    data: PaymentCreate, 
    db: AsyncSession = Depends(get_db), 
    user: User = Depends(get_current_user)
):
    service = PaymentService(db)
    company_id = await get_default_company_id(db)
    if not company_id: return StandardResponse(success=False, message="No company found", error_code="NO_COMPANY")
    
    payment = await service.create_payment(data, company_id, user.id)
    return StandardResponse(success=True, message="Payment registered", data=payment)

@router.get("/", response_model=StandardResponse[List[PaymentResponse]])
async def list_payments(skip: int = 0, limit: int = 50, db: AsyncSession = Depends(get_db)):
    service = PaymentService(db)
    company_id = await get_default_company_id(db)
    if not company_id: return StandardResponse(success=True, message="No company found", data=[])
    
    payments = await service.get_payments(company_id, skip, limit)
    return StandardResponse(success=True, message="Payments fetched", data=payments)

@router.get("/{id}", response_model=StandardResponse[PaymentResponse])
async def get_payment(id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    service = PaymentService(db)
    payment = await service.get_payment(id)
    return StandardResponse(success=True, message="Payment details", data=payment)

@router.delete("/{id}", response_model=StandardResponse[None])
async def delete_payment(id: uuid.UUID, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    service = PaymentService(db)
    await service.delete_payment(id, user.id)
    return StandardResponse(success=True, message="Payment reversed and deleted", data=None)

# --- REPORTS ---
@router.get("/reports/aging", response_model=StandardResponse[List[CustomerAgingResponse]])
async def get_aging_report(db: AsyncSession = Depends(get_db)):
    service = PaymentService(db)
    company_id = await get_default_company_id(db)
    if not company_id: return StandardResponse(success=True, message="No company found", data=[])
    
    report = await service.get_aging_report(company_id)
    return StandardResponse(success=True, message="Aging report generated", data=report)