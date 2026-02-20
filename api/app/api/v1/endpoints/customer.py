from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
import uuid

from api.app.core.database import get_db
from api.app.core.permissions import get_current_user
from api.app.models.user import User
from api.app.services.customer_service import CustomerService
from api.app.schemas.customer import CustomerCreate, CustomerUpdate, CustomerResponse
from api.app.schemas.response import StandardResponse

router = APIRouter()

@router.post("/", response_model=StandardResponse[CustomerResponse])
async def create_customer(
    data: CustomerCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user)
):
    service = CustomerService(db)
    # Quick fix: Get company ID (Same as Inventory)
    from api.app.models.company import Company
    from sqlalchemy import select
    result = await db.execute(select(Company.id).limit(1))
    company_id = result.scalar_one()
    
    customer = await service.create_customer(data, company_id, user.id)
    return StandardResponse(success=True, message="Customer created", data=customer)

@router.get("/", response_model=StandardResponse[List[CustomerResponse]])
async def list_customers(
    search: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    service = CustomerService(db)
    from api.app.models.company import Company
    from sqlalchemy import select
    result = await db.execute(select(Company.id).limit(1))
    company_id = result.scalar_one()
    
    customers = await service.get_customers(company_id, search, skip, limit)
    return StandardResponse(success=True, message="Customers fetched", data=customers)

@router.get("/{id}", response_model=StandardResponse[CustomerResponse])
async def get_customer(id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    service = CustomerService(db)
    customer = await service.get_customer(id)
    return StandardResponse(success=True, message="Customer details", data=customer)

@router.put("/{id}", response_model=StandardResponse[CustomerResponse])
async def update_customer(
    id: uuid.UUID,
    data: CustomerUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user)
):
    service = CustomerService(db)
    customer = await service.update_customer(id, data, user.id)
    return StandardResponse(success=True, message="Customer updated", data=customer)

@router.delete("/{id}", response_model=StandardResponse[None])
async def delete_customer(
    id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user)
):
    service = CustomerService(db)
    await service.delete_customer(id, user.id)
    return StandardResponse(success=True, message="Customer deleted", data=None)
