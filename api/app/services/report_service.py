import uuid
from datetime import datetime, timedelta
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from api.app.repositories.report_repository import ReportRepository
from api.app.services.inventory_service import InventoryService
from api.app.schemas.report import (
    SalesTrendResponse, SalesDataPoint, TopProductItem, 
    KPIResponse, StockMoveReportItem, ValuationReportItem
)

class ReportService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = ReportRepository(session)
        self.inventory = InventoryService(session) 

    async def get_sales_dashboard(self, company_id: uuid.UUID, days: int = 30) -> SalesTrendResponse:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        rows = await self.repo.get_sales_trend(company_id, start_date, end_date)
        
        data_points = []
        total_rev = 0.0
        total_count = 0
        for r in rows:
            rev = float(r.total_sales or 0)
            count = int(r.order_count or 0)
            data_points.append(SalesDataPoint(date=r.sale_date, total_sales=rev, order_count=count))
            total_rev += rev
            total_count += count
            
        return SalesTrendResponse(data=data_points, total_revenue=total_rev, total_orders=total_count)

    async def get_top_products(self, company_id: uuid.UUID) -> List[TopProductItem]:
        rows = await self.repo.get_top_products(company_id)
        return [
            TopProductItem(product_name=r.name, sku=r.sku, total_sold=float(r.total_qty or 0), revenue=float(r.revenue or 0)) 
            for r in rows
        ]

    async def get_kpi_summary(self, company_id: uuid.UUID) -> KPIResponse:
        stats = await self.repo.get_kpis(company_id)
        stock_report = await self.inventory.get_stock_report(company_id)
        low_stock_count = sum(1 for item in stock_report if item.status == "LOW_STOCK")
        return KPIResponse(
            total_revenue=float(stats["revenue"]),
            total_orders=int(stats["orders"]),
            pending_approvals=int(stats["approvals"]),
            low_stock_items=low_stock_count
        )

    # --- INVENTORY METHODS (These were missing) ---
    
    async def get_inventory_movements(
        self, 
        company_id: uuid.UUID, 
        days: int = 30,
        warehouse_id: Optional[uuid.UUID] = None
    ) -> List[StockMoveReportItem]:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        rows = await self.repo.get_stock_movements(company_id, start_date, end_date, warehouse_id)
        return [
            StockMoveReportItem(
                id=r.id,
                date=r.date,
                reference=r.reference,
                move_type=r.move_type,
                product_name=r.product_name,
                sku=r.sku,
                warehouse_name=r.warehouse_name,
                quantity=float(r.quantity)
            ) for r in rows
        ]

    async def get_inventory_valuation(
        self, 
        company_id: uuid.UUID,
        warehouse_id: Optional[uuid.UUID] = None
    ) -> List[ValuationReportItem]:
        rows = await self.repo.get_stock_valuation(company_id, warehouse_id)
        return [
            ValuationReportItem(
                product_id=r.product_id,
                product_name=r.product_name,
                sku=r.sku,
                quantity_on_hand=float(r.quantity_on_hand or 0),
                unit_cost=float(r.unit_cost or 0),
                total_value=float(r.total_value or 0)
            ) for r in rows
        ]