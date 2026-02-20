from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
import uuid

from api.app.core.database import get_db
from api.app.models.company import Company
from sqlalchemy import select
from api.app.services.report_service import ReportService
from api.app.schemas.report import (
    SalesTrendResponse, TopProductItem, KPIResponse,
    StockMoveReportItem, ValuationReportItem
)
from api.app.schemas.response import StandardResponse

router = APIRouter()

async def get_default_company_id(db: AsyncSession) -> uuid.UUID:
    query = select(Company.id).order_by(Company.created_at.asc()).limit(1)
    result = await db.execute(query)
    try: return result.scalar_one()
    except: return None

@router.get("/dashboard/sales", response_model=StandardResponse[SalesTrendResponse])
async def get_sales_trend(
    days: int = 30,
    db: AsyncSession = Depends(get_db)
):
    service = ReportService(db)
    company_id = await get_default_company_id(db)
    if not company_id: return StandardResponse(success=True, message="No company", data=None)
    
    data = await service.get_sales_dashboard(company_id, days)
    return StandardResponse(success=True, message="Sales trend fetched", data=data)

@router.get("/dashboard/top-products", response_model=StandardResponse[List[TopProductItem]])
async def get_top_products(db: AsyncSession = Depends(get_db)):
    service = ReportService(db)
    company_id = await get_default_company_id(db)
    if not company_id: return StandardResponse(success=True, message="No company", data=[])
    
    data = await service.get_top_products(company_id)
    return StandardResponse(success=True, message="Top products fetched", data=data)

@router.get("/dashboard/kpi", response_model=StandardResponse[KPIResponse])
async def get_kpi_summary(db: AsyncSession = Depends(get_db)):
    service = ReportService(db)
    company_id = await get_default_company_id(db)
    if not company_id: return StandardResponse(success=True, message="No company", data=None)
    
    data = await service.get_kpi_summary(company_id)
    return StandardResponse(success=True, message="KPIs fetched", data=data)

# --- NEW: INVENTORY REPORTS ---

@router.get("/inventory/movements", response_model=StandardResponse[List[StockMoveReportItem]])
async def get_inventory_movements(
    days: int = 30,
    warehouse_id: Optional[uuid.UUID] = None,
    db: AsyncSession = Depends(get_db)
):
    service = ReportService(db)
    company_id = await get_default_company_id(db)
    if not company_id: return StandardResponse(success=True, message="No company", data=[])
    
    data = await service.get_inventory_movements(company_id, days, warehouse_id)
    return StandardResponse(success=True, message="Movements fetched", data=data)

@router.get("/inventory/valuation", response_model=StandardResponse[List[ValuationReportItem]])
async def get_inventory_valuation(
    warehouse_id: Optional[uuid.UUID] = None,
    db: AsyncSession = Depends(get_db)
):
    service = ReportService(db)
    company_id = await get_default_company_id(db)
    if not company_id: return StandardResponse(success=True, message="No company", data=[])
    
    data = await service.get_inventory_valuation(company_id, warehouse_id)
    return StandardResponse(success=True, message="Valuation report fetched", data=data)