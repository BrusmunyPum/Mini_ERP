from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
import uuid

from api.app.core.database import get_db
from api.app.core.permissions import get_current_user
from api.app.models.user import User
from api.app.schemas.company import (
    CompanyCreate, CompanyUpdate, CompanyResponse,
    BranchCreate, BranchUpdate, BranchResponse,
    WarehouseCreate, WarehouseUpdate, WarehouseResponse
)
from api.app.schemas.response import StandardResponse
from api.app.services.company_service import CompanyService

router = APIRouter()

# --- BRANCH ---
@router.post("/branches", response_model=StandardResponse[BranchResponse])
async def create_branch(data: BranchCreate, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    service = CompanyService(db)
    branch = await service.create_branch(data, user.id)
    return StandardResponse(success=True, message="Branch created", data=branch)

@router.get("/branches", response_model=StandardResponse[List[BranchResponse]])
async def list_branches(db: AsyncSession = Depends(get_db)):
    service = CompanyService(db)
    branches = await service.get_branches()
    return StandardResponse(success=True, message="Branches fetched", data=branches)

@router.get("/branches/{id}", response_model=StandardResponse[BranchResponse])
async def get_branch(id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    service = CompanyService(db)
    branch = await service.get_branch(id)
    return StandardResponse(success=True, message="Branch details", data=branch)

@router.put("/branches/{id}", response_model=StandardResponse[BranchResponse])
async def update_branch(id: uuid.UUID, data: BranchUpdate, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    service = CompanyService(db)
    branch = await service.update_branch(id, data, user.id)
    return StandardResponse(success=True, message="Branch updated", data=branch)

@router.delete("/branches/{id}", response_model=StandardResponse[None])
async def delete_branch(id: uuid.UUID, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    service = CompanyService(db)
    await service.delete_branch(id, user.id)
    return StandardResponse(success=True, message="Branch deleted", data=None)

# --- WAREHOUSE ---
@router.post("/warehouses", response_model=StandardResponse[WarehouseResponse])
async def create_warehouse(data: WarehouseCreate, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    service = CompanyService(db)
    wh = await service.create_warehouse(data, user.id)
    return StandardResponse(success=True, message="Warehouse created", data=wh)

@router.get("/warehouses", response_model=StandardResponse[List[WarehouseResponse]])
async def list_warehouses(db: AsyncSession = Depends(get_db)):
    service = CompanyService(db)
    warehouses = await service.get_warehouses()
    return StandardResponse(success=True, message="Warehouses fetched", data=warehouses)

@router.get("/warehouses/{id}", response_model=StandardResponse[WarehouseResponse])
async def get_warehouse(id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    service = CompanyService(db)
    wh = await service.get_warehouse(id)
    return StandardResponse(success=True, message="Warehouse details", data=wh)

@router.put("/warehouses/{id}", response_model=StandardResponse[WarehouseResponse])
async def update_warehouse(id: uuid.UUID, data: WarehouseUpdate, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    service = CompanyService(db)
    wh = await service.update_warehouse(id, data, user.id)
    return StandardResponse(success=True, message="Warehouse updated", data=wh)

@router.delete("/warehouses/{id}", response_model=StandardResponse[None])
async def delete_warehouse(id: uuid.UUID, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    service = CompanyService(db)
    await service.delete_warehouse(id, user.id)
    return StandardResponse(success=True, message="Warehouse deleted", data=None)

# --- COMPANY ---
@router.post("/", response_model=StandardResponse[CompanyResponse])
async def create_company(data: CompanyCreate, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    service = CompanyService(db)
    company = await service.create_company(data, user.id)
    return StandardResponse(success=True, message="Company created", data=company)

@router.get("/", response_model=StandardResponse[List[CompanyResponse]])
async def list_companies(db: AsyncSession = Depends(get_db)):
    service = CompanyService(db)
    companies = await service.get_companies()
    return StandardResponse(success=True, message="Companies fetched", data=companies)

@router.get("/{id}", response_model=StandardResponse[CompanyResponse])
async def get_company(id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    service = CompanyService(db)
    company = await service.get_company(id)
    return StandardResponse(success=True, message="Company details", data=company)

@router.put("/{id}", response_model=StandardResponse[CompanyResponse])
async def update_company(id: uuid.UUID, data: CompanyUpdate, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    service = CompanyService(db)
    company = await service.update_company(id, data, user.id)
    return StandardResponse(success=True, message="Company updated", data=company)

@router.delete("/{id}", response_model=StandardResponse[None])
async def delete_company(id: uuid.UUID, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    service = CompanyService(db)
    await service.delete_company(id, user.id)
    return StandardResponse(success=True, message="Company deleted", data=None)