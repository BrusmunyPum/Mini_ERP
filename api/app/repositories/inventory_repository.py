from typing import List, Optional
import uuid
from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from api.app.models.inventory import Item, Category, StockMove, StockMoveLine

class InventoryRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    # --- CATEGORIES (Restored) ---
    async def create_category(self, category: Category) -> Category:
        self.session.add(category)
        await self.session.flush()
        await self.session.refresh(category)
        return category

    async def get_categories(self) -> List[Category]:
        result = await self.session.execute(select(Category))
        return list(result.scalars().all())
    
    async def get_category(self, cat_id: uuid.UUID) -> Optional[Category]:
        return await self.session.get(Category, cat_id)
    
    async def update_category(self, category: Category) -> Category:
        self.session.add(category)
        await self.session.flush()
        await self.session.refresh(category)
        return category

    async def delete_category(self, category: Category) -> None:
        await self.session.delete(category)
        await self.session.flush()

    # --- ITEMS ---
    async def create_item(self, item: Item) -> Item:
        self.session.add(item)
        await self.session.flush()
        # Refresh with relationships
        query = (
            select(Item)
            .options(
                selectinload(Item.category),
                selectinload(Item.unit),
                selectinload(Item.tax)
            )
            .where(Item.id == item.id)
        )
        result = await self.session.execute(query)
        return result.scalar_one()

    async def get_items(
        self, 
        company_id: uuid.UUID, 
        skip: int = 0, 
        limit: int = 100,
        search: Optional[str] = None
    ) -> List[Item]:
        query = select(Item).where(Item.company_id == company_id)
        
        if search:
            search_term = f"%{search}%"
            query = query.where(
                or_(
                    Item.name.ilike(search_term),
                    Item.sku.ilike(search_term),
                    Item.barcode.ilike(search_term)
                )
            )
        
        query = query.options(
            selectinload(Item.category),
            selectinload(Item.unit),
            selectinload(Item.tax)
        ).offset(skip).limit(limit)
        
        result = await self.session.execute(query)
        return list(result.scalars().all())
    
    async def get_item(self, item_id: uuid.UUID) -> Optional[Item]:
        query = select(Item).options(
            selectinload(Item.category), selectinload(Item.unit), selectinload(Item.tax)
        ).where(Item.id == item_id)
        result = await self.session.execute(query)
        return result.scalar_one_or_none()
    
    async def update_item(self, item: Item) -> Item:
        self.session.add(item)
        await self.session.flush()
        await self.session.refresh(item)
        return item

    async def delete_item(self, item: Item) -> None:
        await self.session.delete(item)
        await self.session.flush()

    # --- STOCK MOVES ---
    async def create_stock_move(self, move: StockMove) -> StockMove:
        self.session.add(move)
        await self.session.flush()
        
        # FIX: Explicitly load lines AND their nested product/warehouse
        query = (
            select(StockMove)
            .options(
                selectinload(StockMove.lines).selectinload(StockMoveLine.product),
                selectinload(StockMove.lines).selectinload(StockMoveLine.warehouse)
            )
            .where(StockMove.id == move.id)
        )
        result = await self.session.execute(query)
        return result.scalar_one()

    async def get_stock_moves(self, company_id: uuid.UUID, skip: int = 0, limit: int = 50) -> List[StockMove]:
        query = (
            select(StockMove)
            .where(StockMove.company_id == company_id)
            .options(
                selectinload(StockMove.lines).selectinload(StockMoveLine.product),
                selectinload(StockMove.lines).selectinload(StockMoveLine.warehouse)
            )
            .order_by(StockMove.date.desc())
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(query)
        return list(result.scalars().all())
    
    async def get_stock_move(self, move_id: uuid.UUID) -> Optional[StockMove]:
        query = (
            select(StockMove)
            .options(
                selectinload(StockMove.lines).selectinload(StockMoveLine.product),
                selectinload(StockMove.lines).selectinload(StockMoveLine.warehouse)
            )
            .where(StockMove.id == move_id)
        )
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    # --- REPORTING ---
    async def get_stock_on_hand(self, company_id: uuid.UUID, warehouse_id: Optional[uuid.UUID] = None) -> List[dict]:
        query = (
            select(
                StockMoveLine.product_id,
                StockMoveLine.warehouse_id,
                func.sum(StockMoveLine.quantity).label("total_qty")
            )
            .join(StockMove, StockMoveLine.move_id == StockMove.id)
            .where(StockMove.company_id == company_id)
            .group_by(StockMoveLine.product_id, StockMoveLine.warehouse_id)
        )

        if warehouse_id:
            query = query.where(StockMoveLine.warehouse_id == warehouse_id)

        result = await self.session.execute(query)
        return result.all()