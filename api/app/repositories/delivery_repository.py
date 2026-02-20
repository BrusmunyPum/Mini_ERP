from typing import List, Optional
import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from api.app.models.delivery import DeliveryNote, DeliveryLine

class DeliveryRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, delivery: DeliveryNote) -> DeliveryNote:
        self.session.add(delivery)
        await self.session.flush()
        # Refresh with full graph
        query = (
            select(DeliveryNote)
            .options(
                selectinload(DeliveryNote.lines).selectinload(DeliveryLine.item),
                selectinload(DeliveryNote.lines).selectinload(DeliveryLine.warehouse),
                selectinload(DeliveryNote.sales_order)
            )
            .where(DeliveryNote.id == delivery.id)
        )
        return (await self.session.execute(query)).scalar_one()

    async def get(self, id: uuid.UUID) -> Optional[DeliveryNote]:
        query = (
            select(DeliveryNote)
            .options(
                selectinload(DeliveryNote.lines).selectinload(DeliveryLine.item),
                selectinload(DeliveryNote.lines).selectinload(DeliveryLine.warehouse)
            )
            .where(DeliveryNote.id == id)
        )
        return (await self.session.execute(query)).scalar_one_or_none()

    async def get_all(self, company_id: uuid.UUID, skip: int = 0, limit: int = 50) -> List[DeliveryNote]:
        query = (
            select(DeliveryNote)
            .where(DeliveryNote.company_id == company_id)
            .order_by(DeliveryNote.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return list((await self.session.execute(query)).scalars().all())

    async def update(self, delivery: DeliveryNote) -> DeliveryNote:
        self.session.add(delivery)
        await self.session.flush()
        await self.session.refresh(delivery)
        return delivery
    
    async def delete(self, delivery: DeliveryNote) -> None:
        await self.session.delete(delivery)
        await self.session.flush()
        