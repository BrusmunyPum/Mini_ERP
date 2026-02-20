import uuid
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from api.app.repositories.user_repository import UserRepository
from api.app.services.audit_service import AuditService
from api.app.models.user import User
from api.app.schemas.user import UserUpdate
from api.app.core.security import get_password_hash

class UserService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = UserRepository(session)
        self.audit = AuditService(session)

    async def get_users(self, skip: int = 0, limit: int = 100) -> List[User]:
        return await self.repo.get_all(skip, limit)

    async def get_user(self, user_id: uuid.UUID) -> User:
        user = await self.repo.get(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return user

    async def update_user(self, target_user_id: uuid.UUID, data: UserUpdate, admin_id: uuid.UUID) -> User:
        user = await self.get_user(target_user_id)
        
        update_data = data.model_dump(exclude_unset=True)
        # Hash password if provided
        if "password" in update_data:
            update_data["hashed_password"] = get_password_hash(update_data.pop("password"))
        
        # Audit snapshot
        old_data = {"email": user.email, "is_active": user.is_active}
        
        for key, value in update_data.items():
            setattr(user, key, value)
            
        updated_user = await self.repo.update(user)
        
        await self.audit.log("UPDATE", "User", user.id, user_id=admin_id, changes={"before": old_data, "updated_keys": list(update_data.keys())})
        await self.session.commit()
        return updated_user

    async def delete_user(self, target_user_id: uuid.UUID, admin_id: uuid.UUID):
        user = await self.get_user(target_user_id)
        # Prevent deleting yourself
        if user.id == admin_id:
            raise HTTPException(status_code=400, detail="Cannot delete your own account")
            
        await self.audit.log("DELETE", "User", user.id, user_id=admin_id, changes={"email": user.email})
        await self.repo.delete(user)
        await self.session.commit()