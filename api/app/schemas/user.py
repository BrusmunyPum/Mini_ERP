from pydantic import BaseModel, EmailStr, Field
from typing import Optional
import uuid
from datetime import datetime
from api.app.schemas.rbac import RoleResponse 
from typing import List


# Base properties
class UserBase(BaseModel):
    email: EmailStr
    full_name: Optional[str] = None
    is_active: Optional[bool] = True
    is_superuser: bool = False

# Received on Creation (Auth Service)
class UserCreate(UserBase):
    password: str

# Received on Update (Admin Service)
class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    password: Optional[str] = None
    is_active: Optional[bool] = None
    is_superuser: Optional[bool] = None

# Returned to API
class UserResponse(UserBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# Properties for login (Restored)
class UserLogin(BaseModel):
    email: EmailStr
    password: str
    
class UserWithRoles(UserResponse):
    roles: List[RoleResponse] = []
    
    # Helper to flatten permissions for UI
    permissions: List[str] = []