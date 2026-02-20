from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
import uuid

from api.app.core.database import get_db
from api.app.core.permissions import get_current_user
from api.app.models.user import User
from api.app.services.approval_service import ApprovalService
from api.app.schemas.approval import (
    RuleCreate, RuleResponse, RequestResponse, 
    ApprovalAction, RuleUpdate 
)
from api.app.schemas.response import StandardResponse
from api.app.models.company import Company
from sqlalchemy import select

router = APIRouter()

async def get_default_company_id(db: AsyncSession) -> uuid.UUID:
    query = select(Company.id).order_by(Company.created_at.asc()).limit(1)
    result = await db.execute(query)
    try: return result.scalar_one()
    except: return None

# --- RULES ---
@router.post("/rules", response_model=StandardResponse[RuleResponse])
async def create_rule(data: RuleCreate, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    service = ApprovalService(db)
    company_id = await get_default_company_id(db)
    if not company_id: return StandardResponse(success=False, message="No company found", error_code="NO_COMPANY")
    
    rule = await service.create_rule(data, company_id, user.id)
    return StandardResponse(success=True, message="Approval rule created", data=rule)

@router.get("/rules", response_model=StandardResponse[List[RuleResponse]])
async def list_rules(db: AsyncSession = Depends(get_db)):
    service = ApprovalService(db)
    company_id = await get_default_company_id(db)
    rules = await service.get_rules(company_id)
    return StandardResponse(success=True, message="Rules fetched", data=rules)

@router.get("/rules/{id}", response_model=StandardResponse[RuleResponse])
async def get_rule(id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    service = ApprovalService(db)
    rule = await service.get_rule(id)
    return StandardResponse(success=True, message="Rule details", data=rule)

@router.put("/rules/{id}", response_model=StandardResponse[RuleResponse])
async def update_rule(
    id: uuid.UUID, 
    data: RuleUpdate, 
    db: AsyncSession = Depends(get_db), 
    user: User = Depends(get_current_user)
):
    service = ApprovalService(db)
    rule = await service.update_rule(id, data, user.id)
    return StandardResponse(success=True, message="Rule updated", data=rule)

@router.delete("/rules/{id}", response_model=StandardResponse[None])
async def delete_rule(
    id: uuid.UUID, 
    db: AsyncSession = Depends(get_db), 
    user: User = Depends(get_current_user)
):
    service = ApprovalService(db)
    await service.delete_rule(id, user.id)
    return StandardResponse(success=True, message="Rule deleted", data=None)

# --- REQUESTS ---
@router.get("/requests/pending", response_model=StandardResponse[List[RequestResponse]])
async def list_pending_requests(db: AsyncSession = Depends(get_db)):
    service = ApprovalService(db)
    company_id = await get_default_company_id(db)
    reqs = await service.get_pending_requests(company_id)
    return StandardResponse(success=True, message="Pending approvals fetched", data=reqs)

@router.post("/requests/{id}/action", response_model=StandardResponse[RequestResponse])
async def process_approval_action(
    id: uuid.UUID, 
    data: ApprovalAction, 
    db: AsyncSession = Depends(get_db), 
    user: User = Depends(get_current_user)
):
    service = ApprovalService(db)
    req = await service.process_action(id, data, user)
    return StandardResponse(success=True, message=f"Request {data.action}ed", data=req)