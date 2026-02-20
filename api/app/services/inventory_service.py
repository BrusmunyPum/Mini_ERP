from typing import List, Optional
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from api.app.repositories.inventory_repository import InventoryRepository
from api.app.services.audit_service import AuditService
from api.app.models.inventory import Item, Category, StockMove, StockMoveLine, MoveType
from api.app.models.company import Warehouse
from api.app.schemas.inventory import ItemCreate, CategoryCreate, StockMoveCreate, StockReportItem
from fastapi import HTTPException # Ensure this is imported

class InventoryService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = InventoryRepository(session)
        self.audit = AuditService(session)

    # --- CATEGORY LOGIC ---
    async def create_category(self, data: CategoryCreate, user_id: uuid.UUID) -> Category:
        cat = Category(**data.model_dump())
        new_cat = await self.repo.create_category(cat)
        
        # FIX: mode='json' ensures UUIDs become strings
        await self.audit.log("CREATE", "Category", new_cat.id, user_id=user_id, changes=data.model_dump(mode='json'))
        await self.session.commit()
        return new_cat

    async def get_categories(self) -> List[Category]:
        return await self.repo.get_categories()
    
    async def get_category(self, id: uuid.UUID) -> Category:
        cat = await self.repo.get_category(id)
        if not cat: raise HTTPException(404, "Category not found")
        return cat

    async def update_category(self, id: uuid.UUID, data: CategoryCreate, user_id: uuid.UUID) -> Category:
        cat = await self.get_category(id)
        
        # Capture old state for audit (manually convert UUIDs if any)
        old_data = {"name": cat.name, "description": cat.description}
        
        # Apply updates
        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(cat, key, value)
            
        updated = await self.repo.update_category(cat)
        
        # FIX: mode='json'
        await self.audit.log("UPDATE", "Category", cat.id, user_id=user_id, changes=data.model_dump(exclude_unset=True, mode='json'))
        await self.session.commit()
        return updated

    async def delete_category(self, id: uuid.UUID, user_id: uuid.UUID):
        cat = await self.get_category(id)
        await self.audit.log("DELETE", "Category", cat.id, user_id=user_id, changes={"name": cat.name})
        await self.repo.delete_category(cat)
        await self.session.commit()

    # --- ITEM LOGIC ---
    async def create_item(self, data: ItemCreate, company_id: uuid.UUID, user_id: uuid.UUID) -> Item:
        # data.model_dump() keeps UUIDs as objects for SQLAlchemy model creation (which is correct)
        item = Item(**data.model_dump(), company_id=company_id)
        new_item = await self.repo.create_item(item)
        
        # FIX: mode='json' converts UUIDs to strings for Audit Log (JSON column)
        await self.audit.log("CREATE", "Item", new_item.id, user_id=user_id, changes=data.model_dump(mode='json'))
        await self.session.commit()
        return new_item

    async def get_item(self, id: uuid.UUID) -> Item:
        item = await self.repo.get_item(id)
        if not item: raise HTTPException(404, "Item not found")
        return item

    async def update_item(self, item_id: uuid.UUID, data: ItemCreate, user_id: uuid.UUID) -> Item:
        item = await self.get_item(item_id)
        
        # Apply updates (Standard Pydantic dump for SQLAlchemy assignment)
        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(item, key, value)
            
        updated = await self.repo.update_item(item)
        
        # FIX: Use mode='json' here to fix the "UUID is not JSON serializable" error
        safe_changes = data.model_dump(exclude_unset=True, mode='json')
        
        await self.audit.log("UPDATE", "Item", item.id, user_id=user_id, changes=safe_changes)
        await self.session.commit()
        return updated

    async def delete_item(self, item_id: uuid.UUID, user_id: uuid.UUID):
        item = await self.get_item(item_id)
        await self.audit.log("DELETE", "Item", item.id, user_id=user_id, changes={"sku": item.sku})
        await self.repo.delete_item(item)
        await self.session.commit()

    async def get_items(self, company_id: uuid.UUID, search: str = None) -> List[Item]:
        return await self.repo.get_items(company_id, search=search)

    # --- LEDGER LOGIC ---
    async def create_stock_move(self, data: StockMoveCreate, company_id: uuid.UUID, user_id: uuid.UUID) -> StockMove:
        move = StockMove(
            company_id=company_id,
            reference=data.reference,
            move_type=data.move_type,
            date=data.date,
            notes=data.notes,
            created_by=user_id
        )
        
        multiplier = 1
        if data.move_type == MoveType.OUTBOUND:
            multiplier = -1
        
        move_lines = []
        for line in data.lines:
            final_qty = line.quantity * multiplier
            db_line = StockMoveLine(
                product_id=line.product_id,
                warehouse_id=line.warehouse_id,
                quantity=final_qty
            )
            move_lines.append(db_line)
        
        move.lines = move_lines
        
        new_move = await self.repo.create_stock_move(move)
        
        # FIX: mode='json'
        await self.audit.log("CREATE", "StockMove", new_move.id, user_id=user_id, changes=data.model_dump(mode='json'))
        await self.session.commit()
        
        return new_move

    async def get_stock_moves(self, company_id: uuid.UUID, skip: int = 0, limit: int = 50) -> List[StockMove]:
        return await self.repo.get_stock_moves(company_id, skip, limit)

    async def get_stock_move(self, id: uuid.UUID) -> StockMove:
        move = await self.repo.get_stock_move(id)
        if not move: raise HTTPException(404, "Stock move not found")
        return move

    # --- REPORT LOGIC ---
    async def get_stock_report(self, company_id: uuid.UUID) -> List[StockReportItem]:
        rows = await self.repo.get_stock_on_hand(company_id)
        report = []
        for row in rows:
            item = await self.session.get(Item, row.product_id)
            wh = await self.session.get(Warehouse, row.warehouse_id)
            
            if item and wh:
                status = "OK"
                if row.total_qty <= item.reorder_level:
                    status = "LOW_STOCK"
                
                report.append(StockReportItem(
                    product_id=item.id,
                    product_name=item.name,
                    sku=item.sku,
                    warehouse_id=wh.id,
                    warehouse_name=wh.name,
                    on_hand=row.total_qty,
                    reorder_level=item.reorder_level,
                    status=status
                ))
        return report