import uuid
from fastapi import Depends, HTTPException, status
from api.app.models.user import User
from api.app.services.auth_service import AuthService
from sqlalchemy.ext.asyncio import AsyncSession
from api.app.core.database import get_db
from api.app.core.security import jwt
from api.app.core.config import settings
from fastapi.security import OAuth2PasswordBearer

oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_STR}/auth/login")

async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db)
) -> User:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    except jwt.PyJWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate credentials")
    
    # Simple repo lookup (inline for brevity, ideally use Repository)
    result = await db.get(User, uuid.UUID(user_id))
    if not result:
        raise HTTPException(status_code=404, detail="User not found")
    return result

class PermissionChecker:
    def __init__(self, required_permission: str):
        self.required_permission = required_permission

    async def __call__(self, user: User = Depends(get_current_user)):
        # Superusers bypass checks
        if user.is_superuser:
            return True
            
        # Flatten user permissions
        user_permissions = set()
        for role in user.roles:
            for perm in role.permissions:
                user_permissions.add(perm.slug)
        
        if self.required_permission not in user_permissions:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, 
                detail=f"Missing permission: {self.required_permission}"
            )
        return True