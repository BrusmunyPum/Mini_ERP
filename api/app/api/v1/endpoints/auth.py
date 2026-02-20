from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from api.app.core.database import get_db
from api.app.services.auth_service import AuthService
from api.app.schemas.user import UserLogin, UserCreate, UserResponse, UserWithRoles
from api.app.schemas.token import Token
from api.app.schemas.response import StandardResponse
from api.app.core.permissions import get_current_user
from api.app.models.user import User

router = APIRouter()

@router.post("/login", response_model=StandardResponse[Token])
async def login(login_data: UserLogin, db: AsyncSession = Depends(get_db)):
    service = AuthService(db)
    token = await service.authenticate(login_data)
    return StandardResponse(success=True, message="Login successful", data=token)

@router.post("/register", response_model=StandardResponse[UserResponse])
async def register(user_in: UserCreate, db: AsyncSession = Depends(get_db)):
    service = AuthService(db)
    user = await service.register(user_in)
    return StandardResponse(success=True, message="User registered", data=user)

@router.get("/me", response_model=StandardResponse[UserWithRoles])
async def read_users_me(current_user: User = Depends(get_current_user)):
    # Flatten permissions for easy frontend checking
    all_perms = set()
    for role in current_user.roles:
        for perm in role.permissions:
            all_perms.add(perm.slug)
    
    # Construct response with flattened permissions
    user_data = UserWithRoles.model_validate(current_user)
    user_data.permissions = list(all_perms)
    
    return StandardResponse(success=True, message="Profile fetched", data=user_data)