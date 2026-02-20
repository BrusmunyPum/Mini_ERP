from typing import List, Optional
import uuid
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from api.app.models.approval import ApprovalRule, ApprovalRequest, ApprovalStatus, ApprovalDocType

class ApprovalRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    # --- RULES ---
    async def create_rule(self, rule: ApprovalRule) -> ApprovalRule:
        self.session.add(rule)
        await self.session.flush()
        return rule

    async def get_rules(self, company_id: uuid.UUID) -> List[ApprovalRule]:
        query = select(ApprovalRule).where(ApprovalRule.company_id == company_id).options(selectinload(ApprovalRule.role))
        return list((await self.session.execute(query)).scalars().all())

    # --- RULE CRUD EXTENSIONS ---
    async def get_rule(self, rule_id: uuid.UUID) -> Optional[ApprovalRule]:
        query = select(ApprovalRule).where(ApprovalRule.id == rule_id).options(selectinload(ApprovalRule.role))
        return (await self.session.execute(query)).scalar_one_or_none()

    async def update_rule(self, rule: ApprovalRule) -> ApprovalRule:
        self.session.add(rule)
        await self.session.flush()
        await self.session.refresh(rule)
        return rule

    async def delete_rule(self, rule: ApprovalRule) -> None:
        await self.session.delete(rule)
        await self.session.flush()

    async def find_matching_rule(self, company_id: uuid.UUID, doc_type: ApprovalDocType, amount: float) -> Optional[ApprovalRule]:
        # Logic: Find all rules for this doc type where the rule threshold is MET (Rule Min <= Order Amount)
        # Sort by Min Amount DESC to get the "Highest" applicable rule (e.g., specific high-value rule overrides generic rule)
        query = (
            select(ApprovalRule)
            .where(
                ApprovalRule.company_id == company_id,
                ApprovalRule.document_type == doc_type,
                ApprovalRule.min_amount <= amount
            )
            .order_by(ApprovalRule.min_amount.desc())
            .limit(1)
        )
        return (await self.session.execute(query)).scalar_one_or_none()

    # --- REQUESTS ---
    async def create_request(self, req: ApprovalRequest) -> ApprovalRequest:
        self.session.add(req)
        await self.session.flush()
        return req

    async def get_request(self, id: uuid.UUID) -> Optional[ApprovalRequest]:
        query = select(ApprovalRequest).options(selectinload(ApprovalRequest.rule).selectinload(ApprovalRule.role)).where(ApprovalRequest.id == id)
        return (await self.session.execute(query)).scalar_one_or_none()

    async def get_pending_requests(self, company_id: uuid.UUID) -> List[ApprovalRequest]:
        query = (
            select(ApprovalRequest)
            .where(
                ApprovalRequest.company_id == company_id,
                ApprovalRequest.status == ApprovalStatus.PENDING
            )
            .options(selectinload(ApprovalRequest.requester), selectinload(ApprovalRequest.rule))
            .order_by(ApprovalRequest.created_at.desc())
        )
        return list((await self.session.execute(query)).scalars().all())
    
    async def update(self, req: ApprovalRequest) -> ApprovalRequest:
        self.session.add(req)
        await self.session.flush()
        await self.session.refresh(req)
        return req