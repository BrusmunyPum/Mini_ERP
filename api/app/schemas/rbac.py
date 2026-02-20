from pydantic import BaseModel
from typing import List
import uuid

class PermissionBase(BaseModel):
    slug: str
    description: str | None = None

class RoleBase(BaseModel):
    name: str
    description: str | None = None

class RoleResponse(RoleBase):
    id: uuid.UUID
    permissions: List[PermissionBase] = []

    class Config:
        from_attributes = True