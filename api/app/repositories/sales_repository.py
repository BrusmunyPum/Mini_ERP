from typing import List, Optional
import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from api.app.models.sales import SalesOrder, SalesOrderLine, SalesQuote, SalesQuoteLine

class SalesRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    # --- QUOTES ---
    async def create_quote(self, quote: SalesQuote) -> SalesQuote:
        self.session.add(quote)
        await self.session.flush()
        
        query = (
            select(SalesQuote)
            .where(SalesQuote.id == quote.id)
            .options(
                selectinload(SalesQuote.customer),
                selectinload(SalesQuote.lines).selectinload(SalesQuoteLine.item)
            )
        )
        result = await self.session.execute(query)
        return result.scalar_one()

    async def get_quotes(self, company_id: uuid.UUID, skip: int = 0, limit: int = 50) -> List[SalesQuote]:
        query = (
            select(SalesQuote)
            .where(SalesQuote.company_id == company_id)
            .options(
                selectinload(SalesQuote.customer),
                selectinload(SalesQuote.lines).selectinload(SalesQuoteLine.item)
            )
            .order_by(SalesQuote.created_at.desc())
            .offset(skip).limit(limit)
        )
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def get_quote(self, id: uuid.UUID) -> Optional[SalesQuote]:
        query = (
            select(SalesQuote)
            .where(SalesQuote.id == id)
            .options(
                selectinload(SalesQuote.customer),
                selectinload(SalesQuote.lines).selectinload(SalesQuoteLine.item)
            )
        )
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    # --- ORDERS ---
    async def create_order(self, order: SalesOrder) -> SalesOrder:
        self.session.add(order)
        await self.session.flush()
        
        query = (
            select(SalesOrder)
            .where(SalesOrder.id == order.id)
            .options(
                selectinload(SalesOrder.customer),
                selectinload(SalesOrder.lines).selectinload(SalesOrderLine.item)
            )
        )
        result = await self.session.execute(query)
        return result.scalar_one()

    async def get_orders(self, company_id: uuid.UUID, skip: int = 0, limit: int = 50) -> List[SalesOrder]:
        query = (
            select(SalesOrder)
            .where(SalesOrder.company_id == company_id)
            .options(
                selectinload(SalesOrder.customer),
                selectinload(SalesOrder.lines).selectinload(SalesOrderLine.item)
            )
            .order_by(SalesOrder.created_at.desc())
            .offset(skip).limit(limit)
        )
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def get_order(self, id: uuid.UUID) -> Optional[SalesOrder]:
        query = (
            select(SalesOrder)
            .where(SalesOrder.id == id)
            .options(
                selectinload(SalesOrder.customer),
                selectinload(SalesOrder.lines).selectinload(SalesOrderLine.item)
            )
        )
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    # --- SHARED/GENERIC ---
    async def update(self, entity) -> any:
        self.session.add(entity)
        await self.session.flush()
        # Note: We don't use refresh() here for full objects to avoid losing the eager loads.
        # The caller (Service) handles returning the properly loaded object if needed.
        return entity

    async def delete_quote(self, quote: SalesQuote) -> None:
        await self.session.delete(quote)
        await self.session.flush()

    async def delete_order(self, order: SalesOrder) -> None:
        await self.session.delete(order)
        await self.session.flush()