from typing import List, Optional
import uuid
from datetime import datetime
from sqlalchemy import select, func, desc, and_
from sqlalchemy.ext.asyncio import AsyncSession
from api.app.models.sales import SalesOrder, SalesOrderLine, OrderStatus
from api.app.models.inventory import Item, StockMove, StockMoveLine
from api.app.models.approval import ApprovalRequest, ApprovalStatus
from api.app.models.company import Warehouse

class ReportRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_sales_trend(
        self, 
        company_id: uuid.UUID, 
        start_date: datetime, 
        end_date: datetime
    ) -> List[dict]:
        date_col = func.date(SalesOrder.date).label("sale_date")
        query = (
            select(
                date_col,
                func.sum(SalesOrder.grand_total).label("total_sales"),
                func.count(SalesOrder.id).label("order_count")
            )
            .where(
                SalesOrder.company_id == company_id,
                SalesOrder.date >= start_date,
                SalesOrder.date <= end_date,
                SalesOrder.status.in_([OrderStatus.CONFIRMED, OrderStatus.FULFILLED])
            )
            .group_by(date_col)
            .order_by(date_col)
        )
        result = await self.session.execute(query)
        return result.all()

    async def get_top_products(self, company_id: uuid.UUID, limit: int = 5) -> List[dict]:
        query = (
            select(
                Item.name,
                Item.sku,
                func.sum(SalesOrderLine.quantity).label("total_qty"),
                func.sum(SalesOrderLine.total).label("revenue")
            )
            .join(SalesOrder, SalesOrderLine.order_id == SalesOrder.id)
            .join(Item, SalesOrderLine.item_id == Item.id)
            .where(
                SalesOrder.company_id == company_id,
                SalesOrder.status.in_([OrderStatus.CONFIRMED, OrderStatus.FULFILLED])
            )
            .group_by(Item.id)
            .order_by(desc("revenue"))
            .limit(limit)
        )
        result = await self.session.execute(query)
        return result.all()

    async def get_kpis(self, company_id: uuid.UUID) -> dict:
        revenue_query = select(func.sum(SalesOrder.grand_total)).where(SalesOrder.company_id == company_id, SalesOrder.status == OrderStatus.CONFIRMED)
        count_query = select(func.count(SalesOrder.id)).where(SalesOrder.company_id == company_id, SalesOrder.status == OrderStatus.CONFIRMED)
        approval_query = select(func.count(ApprovalRequest.id)).where(ApprovalRequest.company_id == company_id, ApprovalRequest.status == ApprovalStatus.PENDING)
        
        total_rev = (await self.session.execute(revenue_query)).scalar() or 0.0
        total_orders = (await self.session.execute(count_query)).scalar() or 0
        pending_apps = (await self.session.execute(approval_query)).scalar() or 0
        
        return {"revenue": total_rev, "orders": total_orders, "approvals": pending_apps}

    # --- INVENTORY REPORTS ---

    async def get_stock_movements(
        self, 
        company_id: uuid.UUID, 
        start_date: datetime, 
        end_date: datetime,
        warehouse_id: Optional[uuid.UUID] = None
    ) -> List[dict]:
        query = (
            select(
                StockMove.id,
                StockMove.date,
                StockMove.reference,
                StockMove.move_type,
                Item.name.label("product_name"),
                Item.sku,
                Warehouse.name.label("warehouse_name"),
                StockMoveLine.quantity
            )
            .join(StockMoveLine, StockMove.id == StockMoveLine.move_id)
            .join(Item, StockMoveLine.product_id == Item.id)
            .join(Warehouse, StockMoveLine.warehouse_id == Warehouse.id)
            .where(
                StockMove.company_id == company_id,
                StockMove.date >= start_date,
                StockMove.date <= end_date
            )
            .order_by(desc(StockMove.date))
        )
        
        if warehouse_id:
            query = query.where(StockMoveLine.warehouse_id == warehouse_id)

        result = await self.session.execute(query)
        return result.all()

    async def get_stock_valuation(
        self, 
        company_id: uuid.UUID,
        warehouse_id: Optional[uuid.UUID] = None
    ) -> List[dict]:
        query = (
            select(
                Item.id.label("product_id"),
                Item.name.label("product_name"),
                Item.sku,
                Item.cost.label("unit_cost"),
                func.sum(StockMoveLine.quantity).label("quantity_on_hand"),
                (func.sum(StockMoveLine.quantity) * Item.cost).label("total_value")
            )
            .join(StockMove, StockMoveLine.move_id == StockMove.id)
            .join(Item, StockMoveLine.product_id == Item.id)
            .where(StockMove.company_id == company_id)
            .group_by(Item.id)
        )

        if warehouse_id:
            query = query.where(StockMoveLine.warehouse_id == warehouse_id)
            
        result = await self.session.execute(query)
        return result.all()