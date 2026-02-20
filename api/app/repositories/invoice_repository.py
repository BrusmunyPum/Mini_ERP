from typing import List, Optional
import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from api.app.models.invoice import SalesInvoice, SalesInvoiceLine

class InvoiceRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, invoice: SalesInvoice) -> SalesInvoice:
        self.session.add(invoice)
        await self.session.flush()
        # Refresh
        query = select(SalesInvoice).options(
            selectinload(SalesInvoice.lines).selectinload(SalesInvoiceLine.item),
            selectinload(SalesInvoice.customer)
        ).where(SalesInvoice.id == invoice.id)
        return (await self.session.execute(query)).scalar_one()

    async def get(self, id: uuid.UUID) -> Optional[SalesInvoice]:
        query = select(SalesInvoice).options(
            selectinload(SalesInvoice.lines).selectinload(SalesInvoiceLine.item),
            selectinload(SalesInvoice.customer)
        ).where(SalesInvoice.id == id)
        return (await self.session.execute(query)).scalar_one_or_none()

    async def get_all(self, company_id: uuid.UUID, skip: int = 0, limit: int = 50) -> List[SalesInvoice]:
        query = select(SalesInvoice).where(SalesInvoice.company_id == company_id).options(selectinload(SalesInvoice.customer)).order_by(SalesInvoice.created_at.desc()).offset(skip).limit(limit)
        return list((await self.session.execute(query)).scalars().all())

    async def update(self, invoice: SalesInvoice) -> SalesInvoice:
        self.session.add(invoice)
        await self.session.flush()
        await self.session.refresh(invoice)
        return invoice
    
    async def delete(self, invoice: SalesInvoice) -> None:
        await self.session.delete(invoice)
        await self.session.flush()