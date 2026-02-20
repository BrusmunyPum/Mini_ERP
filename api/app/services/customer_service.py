import uuid
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException

from api.app.repositories.customer_repository import CustomerRepository
from api.app.services.audit_service import AuditService
from api.app.models.customer import Customer
from api.app.schemas.customer import CustomerCreate, CustomerUpdate

class CustomerService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = CustomerRepository(session)
        self.audit = AuditService(session)

    async def create_customer(self, data: CustomerCreate, company_id: uuid.UUID, user_id: uuid.UUID) -> Customer:
        customer = Customer(**data.model_dump(), company_id=company_id)
        new_customer = await self.repo.create(customer)
        
        await self.audit.log(
            "CREATE", "Customer", new_customer.id, user_id=user_id, 
            changes=data.model_dump(mode='json')
        )
        await self.session.commit()
        return new_customer

    async def get_customers(self, company_id: uuid.UUID, search: str = None, skip: int = 0, limit: int = 100) -> List[Customer]:
        return await self.repo.get_all(company_id, skip, limit, search)

    async def get_customer(self, customer_id: uuid.UUID) -> Customer:
        customer = await self.repo.get(customer_id)
        if not customer:
            raise HTTPException(status_code=404, detail="Customer not found")
        return customer
    
    async def update_customer(self, customer_id: uuid.UUID, data: CustomerUpdate, user_id: uuid.UUID) -> Customer:
        customer = await self.get_customer(customer_id)
        
        # Prepare Audit Changes
        update_data = data.model_dump(exclude_unset=True)
        old_data = {k: getattr(customer, k) for k in update_data.keys()}
        
        # Apply Updates
        for key, value in update_data.items():
            setattr(customer, key, value)
            
        updated_customer = await self.repo.update(customer)
        
        await self.audit.log(
            "UPDATE", "Customer", customer.id, user_id=user_id, 
            changes={"before": old_data, "after": update_data}
        )
        await self.session.commit()
        return updated_customer

    # --- NEW METHOD ---
    async def delete_customer(self, customer_id: uuid.UUID, user_id: uuid.UUID) -> None:
        customer = await self.get_customer(customer_id)
        
        # Audit before delete so we capture the snapshot of what was deleted
        await self.audit.log(
            "DELETE", "Customer", customer.id, user_id=user_id,
            changes={"name": customer.name, "code": customer.code}
        )
        
        await self.repo.delete(customer)
        await self.session.commit()
        