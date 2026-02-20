from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
import uuid

from api.app.core.database import get_db
from api.app.core.permissions import get_current_user
from api.app.models.user import User
from api.app.services.delivery_service import DeliveryService
from api.app.schemas.delivery import DeliveryCreate, DeliveryResponse
from api.app.schemas.response import StandardResponse

router = APIRouter()

@router.post("/", response_model=StandardResponse[DeliveryResponse])
async def create_delivery(
    data: DeliveryCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user)
):
    service = DeliveryService(db)
    # Quick company ID fetch
    from api.app.models.company import Company
    from sqlalchemy import select
    result = await db.execute(select(Company.id).limit(1))
    company_id = result.scalar_one()
    
    delivery = await service.create_delivery(data, company_id, user.id)
    return StandardResponse(success=True, message="Delivery created (Draft)", data=delivery)

@router.get("/", response_model=StandardResponse[List[DeliveryResponse]])
async def list_deliveries(skip: int = 0, limit: int = 50, db: AsyncSession = Depends(get_db)):
    service = DeliveryService(db)
    from api.app.models.company import Company
    from sqlalchemy import select
    result = await db.execute(select(Company.id).limit(1))
    company_id = result.scalar_one()
    
    deliveries = await service.get_deliveries(company_id, skip, limit)
    return StandardResponse(success=True, message="Deliveries fetched", data=deliveries)

@router.get("/{id}", response_model=StandardResponse[DeliveryResponse])
async def get_delivery(id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    service = DeliveryService(db)
    dn = await service.get_delivery(id)
    return StandardResponse(success=True, message="Delivery details", data=dn)

@router.post("/{id}/post", response_model=StandardResponse[DeliveryResponse])
async def post_delivery(id: uuid.UUID, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    service = DeliveryService(db)
    dn = await service.post_delivery(id, user.id)
    return StandardResponse(success=True, message="Delivery posted and Stock updated", data=dn)

@router.put("/{id}", response_model=StandardResponse[DeliveryResponse])
async def update_delivery(
    id: uuid.UUID, 
    data: DeliveryCreate, 
    db: AsyncSession = Depends(get_db), 
    user: User = Depends(get_current_user)
):
    service = DeliveryService(db)
    dn = await service.update_delivery(id, data, user.id)
    return StandardResponse(success=True, message="Delivery updated", data=dn)

@router.delete("/{id}", response_model=StandardResponse[None])
async def delete_delivery(
    id: uuid.UUID, 
    db: AsyncSession = Depends(get_db), 
    user: User = Depends(get_current_user)
):
    service = DeliveryService(db)
    await service.delete_delivery(id, user.id)
    return StandardResponse(success=True, message="Delivery deleted", data=None)