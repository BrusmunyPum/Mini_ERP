from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
import uuid

from api.app.core.database import get_db
from api.app.core.permissions import get_current_user
from api.app.models.user import User
from api.app.schemas.user import UserResponse, UserUpdate
from api.app.schemas.response import StandardResponse
from api.app.services.user_service import UserService

router = APIRouter()

@router.get("/", response_model=StandardResponse[List[UserResponse]])
async def list_users(
    skip: int = 0, limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # In real app: check if current_user.is_superuser
    service = UserService(db)
    users = await service.get_users(skip, limit)
    return StandardResponse(success=True, message="Users fetched", data=users)

@router.put("/{id}", response_model=StandardResponse[UserResponse])
async def update_user(
    id: uuid.UUID,
    data: UserUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    service = UserService(db)
    user = await service.update_user(id, data, current_user.id)
    return StandardResponse(success=True, message="User updated", data=user)

@router.delete("/{id}", response_model=StandardResponse[None])
async def delete_user(
    id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    service = UserService(db)
    await service.delete_user(id, current_user.id)
    return StandardResponse(success=True, message="User deleted", data=None)
