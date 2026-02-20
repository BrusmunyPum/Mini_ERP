from pydantic import BaseModel, EmailStr
from typing import Optional, List
import uuid

# --- WAREHOUSE ---
class WarehouseBase(BaseModel):
    name: str
    code: str

class WarehouseCreate(WarehouseBase):
    branch_id: uuid.UUID

class WarehouseUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None

class WarehouseResponse(WarehouseBase):
    id: uuid.UUID
    branch_id: uuid.UUID
    class Config:
        from_attributes = True

# --- BRANCH ---
class BranchBase(BaseModel):
    name: str
    code: str
    address: Optional[str] = None

class BranchCreate(BranchBase):
    company_id: uuid.UUID

class BranchUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    address: Optional[str] = None

class BranchResponse(BranchBase):
    id: uuid.UUID
    warehouses: List[WarehouseResponse] = []
    class Config:
        from_attributes = True

# --- COMPANY ---
class CompanyBase(BaseModel):
    name: str
    tax_id: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    currency: str = "USD"

class CompanyCreate(CompanyBase):
    pass

class CompanyUpdate(BaseModel):
    name: Optional[str] = None
    tax_id: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    currency: Optional[str] = None

class CompanyResponse(CompanyBase):
    id: uuid.UUID
    branches: List[BranchResponse] = []
    class Config:
        from_attributes = True