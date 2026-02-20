from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from typing import List, Optional
import uuid
from fastapi import HTTPException

from api.app.models.company import Company, Branch, Warehouse
from api.app.schemas.company import (
    CompanyCreate, CompanyUpdate, 
    BranchCreate, BranchUpdate, 
    WarehouseCreate, WarehouseUpdate
)
from api.app.services.audit_service import AuditService

class CompanyService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.audit = AuditService(session)

    # --- COMPANY ---
    async def create_company(self, data: CompanyCreate, user_id: uuid.UUID) -> Company:
        company = Company(**data.model_dump())
        self.session.add(company)
        await self.session.flush()
        await self.audit.log("CREATE", "Company", company.id, user_id=user_id, changes=data.model_dump(mode='json'))
        await self.session.commit()
        query = select(Company).options(selectinload(Company.branches)).where(Company.id == company.id)
        return (await self.session.execute(query)).scalar_one()

    async def get_companies(self) -> List[Company]:
        query = select(Company).options(selectinload(Company.branches))
        result = await self.session.execute(query)
        return list(result.scalars().all())
    
    async def get_company(self, id: uuid.UUID) -> Company:
        # Load branches to be helpful
        query = select(Company).options(selectinload(Company.branches)).where(Company.id == id)
        result = await self.session.execute(query)
        company = result.scalar_one_or_none()
        if not company:
            raise HTTPException(404, "Company not found")
        return company

    async def update_company(self, id: uuid.UUID, data: CompanyUpdate, user_id: uuid.UUID) -> Company:
        company = await self.session.get(Company, id)
        if not company: raise HTTPException(404, "Company not found")
        
        for k, v in data.model_dump(exclude_unset=True).items():
            setattr(company, k, v)
            
        await self.audit.log("UPDATE", "Company", id, user_id=user_id, changes=data.model_dump(exclude_unset=True, mode='json'))
        await self.session.commit()
        await self.session.refresh(company)
        return company

    async def delete_company(self, id: uuid.UUID, user_id: uuid.UUID):
        company = await self.session.get(Company, id)
        if not company: raise HTTPException(404, "Company not found")
        await self.session.delete(company)
        await self.audit.log("DELETE", "Company", id, user_id=user_id)
        await self.session.commit()

    # --- BRANCH ---
    async def get_branches(self, company_id: uuid.UUID = None) -> List[Branch]:
        query = select(Branch).options(selectinload(Branch.warehouses))
        if company_id: query = query.where(Branch.company_id == company_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())
    
    async def get_branch(self, id: uuid.UUID) -> Branch:
        query = select(Branch).options(selectinload(Branch.warehouses)).where(Branch.id == id)
        result = await self.session.execute(query)
        branch = result.scalar_one_or_none()
        if not branch:
            raise HTTPException(404, "Branch not found")
        return branch

    async def create_branch(self, data: BranchCreate, user_id: uuid.UUID) -> Branch:
        branch = Branch(**data.model_dump())
        self.session.add(branch)
        await self.session.flush()
        await self.audit.log("CREATE", "Branch", branch.id, user_id=user_id, changes=data.model_dump(mode='json'))
        await self.session.commit()
        query = select(Branch).options(selectinload(Branch.warehouses)).where(Branch.id == branch.id)
        return (await self.session.execute(query)).scalar_one()

    async def update_branch(self, id: uuid.UUID, data: BranchUpdate, user_id: uuid.UUID) -> Branch:
        branch = await self.session.get(Branch, id)
        if not branch: raise HTTPException(404, "Branch not found")
        for k, v in data.model_dump(exclude_unset=True).items():
            setattr(branch, k, v)
        await self.audit.log("UPDATE", "Branch", id, user_id=user_id, changes=data.model_dump(exclude_unset=True, mode='json'))
        await self.session.commit()
        await self.session.refresh(branch)
        return branch

    async def delete_branch(self, id: uuid.UUID, user_id: uuid.UUID):
        branch = await self.session.get(Branch, id)
        if not branch: raise HTTPException(404, "Branch not found")
        await self.session.delete(branch)
        await self.audit.log("DELETE", "Branch", id, user_id=user_id)
        await self.session.commit()

    # --- WAREHOUSE ---
    async def get_warehouses(self) -> List[Warehouse]:
        query = select(Warehouse)
        result = await self.session.execute(query)
        return list(result.scalars().all())
    
    async def get_warehouse(self, id: uuid.UUID) -> Warehouse:
        wh = await self.session.get(Warehouse, id)
        if not wh:
            raise HTTPException(404, "Warehouse not found")
        return wh

    async def create_warehouse(self, data: WarehouseCreate, user_id: uuid.UUID) -> Warehouse:
        wh = Warehouse(**data.model_dump())
        self.session.add(wh)
        await self.session.flush()
        await self.audit.log("CREATE", "Warehouse", wh.id, user_id=user_id, changes=data.model_dump(mode='json'))
        await self.session.commit()
        await self.session.refresh(wh)
        return wh

    async def update_warehouse(self, id: uuid.UUID, data: WarehouseUpdate, user_id: uuid.UUID) -> Warehouse:
        wh = await self.session.get(Warehouse, id)
        if not wh: raise HTTPException(404, "Warehouse not found")
        for k, v in data.model_dump(exclude_unset=True).items():
            setattr(wh, k, v)
        await self.audit.log("UPDATE", "Warehouse", id, user_id=user_id, changes=data.model_dump(exclude_unset=True, mode='json'))
        await self.session.commit()
        await self.session.refresh(wh)
        return wh

    async def delete_warehouse(self, id: uuid.UUID, user_id: uuid.UUID):
        wh = await self.session.get(Warehouse, id)
        if not wh: raise HTTPException(404, "Warehouse not found")
        await self.session.delete(wh)
        await self.audit.log("DELETE", "Warehouse", id, user_id=user_id)
        await self.session.commit()