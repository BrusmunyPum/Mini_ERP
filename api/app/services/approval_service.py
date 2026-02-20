import uuid
from datetime import datetime
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException

from api.app.repositories.approval_repository import ApprovalRepository
from api.app.services.audit_service import AuditService
from api.app.models.approval import ApprovalRule, ApprovalRequest, ApprovalDocType, ApprovalStatus
from api.app.models.user import User
from api.app.models.sales import OrderStatus
from api.app.models.delivery import DeliveryStatus
from api.app.models.invoice import InvoiceStatus
from api.app.schemas.approval import RuleCreate, ApprovalAction, RuleUpdate

class ApprovalService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = ApprovalRepository(session)
        self.audit = AuditService(session)

    # --- RULE MANAGEMENT ---
    async def create_rule(self, data: RuleCreate, company_id: uuid.UUID, user_id: uuid.UUID) -> ApprovalRule:
        rule = ApprovalRule(**data.model_dump(), company_id=company_id)
        new_rule = await self.repo.create_rule(rule)
        await self.audit.log("CREATE", "ApprovalRule", new_rule.id, user_id=user_id)
        await self.session.commit()
        return new_rule

    async def get_rules(self, company_id: uuid.UUID) -> List[ApprovalRule]:
        return await self.repo.get_rules(company_id)

    async def get_rule(self, rule_id: uuid.UUID) -> ApprovalRule:
        rule = await self.repo.get_rule(rule_id)
        if not rule: raise HTTPException(404, "Approval Rule not found")
        return rule

    async def update_rule(self, rule_id: uuid.UUID, data: RuleUpdate, user_id: uuid.UUID) -> ApprovalRule:
        rule = await self.get_rule(rule_id)
        update_data = data.model_dump(exclude_unset=True)
        old_data = {"min_amount": rule.min_amount, "doc_type": str(rule.document_type)}
        for k, v in update_data.items(): setattr(rule, k, v)
        updated = await self.repo.update_rule(rule)
        await self.audit.log("UPDATE", "ApprovalRule", rule.id, user_id=user_id, changes={"before": old_data, "after": update_data})
        await self.session.commit()
        return updated

    async def delete_rule(self, rule_id: uuid.UUID, user_id: uuid.UUID):
        rule = await self.get_rule(rule_id)
        await self.audit.log("DELETE", "ApprovalRule", rule.id, user_id=user_id)
        await self.repo.delete_rule(rule)
        await self.session.commit()

    # --- APPROVAL CHECK ---
    async def check_and_request_approval(self, doc_type: ApprovalDocType, doc_id: uuid.UUID, amount: float, company_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        rule = await self.repo.find_matching_rule(company_id, doc_type, amount)
        if not rule: return False
        
        req = ApprovalRequest(
            company_id=company_id,
            rule_id=rule.id,
            document_type=doc_type,
            document_ref_id=str(doc_id),
            status=ApprovalStatus.PENDING,
            requested_by=user_id
        )
        await self.repo.create_request(req)
        await self.audit.log("REQUEST_APPROVAL", str(doc_type), doc_id, user_id=user_id)
        return True

    # --- ACTION PROCESSING ---
    async def process_action(self, request_id: uuid.UUID, action_data: ApprovalAction, user: User):
        req = await self.repo.get_request(request_id)
        if not req: raise HTTPException(404, "Request not found")
        if req.status != ApprovalStatus.PENDING: raise HTTPException(400, "Request is not pending")

        required_role_id = req.rule.required_role_id
        user_role_ids = [r.id for r in user.roles]
        if required_role_id not in user_role_ids and not user.is_superuser:
            raise HTTPException(403, "You do not have the required role.")

        if action_data.action == "approve":
            req.status = ApprovalStatus.APPROVED
            await self._trigger_document_approval(req)
        elif action_data.action == "reject":
            req.status = ApprovalStatus.REJECTED
            await self._trigger_document_rejection(req)
        else:
            # FIX: Raise error for typos like "approved"
            raise HTTPException(400, f"Invalid action '{action_data.action}'. Must be 'approve' or 'reject'.")

        req.action_by = user.id
        
        req.action_by = user.id
        req.action_at = datetime.now()
        req.rejection_reason = action_data.reason
        
        await self.repo.update(req)
        await self.audit.log(action_data.action.upper(), "ApprovalRequest", req.id, user_id=user.id)
        await self.session.commit()
        return req

    async def _trigger_document_approval(self, req: ApprovalRequest):
        doc_id = uuid.UUID(req.document_ref_id)
        if req.document_type == ApprovalDocType.SALES_ORDER:
            from api.app.services.sales_service import SalesService
            from api.app.schemas.sales import OrderUpdateStatus
            svc = SalesService(self.session)
            await svc.update_order_status(doc_id, OrderUpdateStatus(status=OrderStatus.CONFIRMED), req.action_by, skip_approval=True)
        elif req.document_type == ApprovalDocType.DELIVERY:
            from api.app.services.delivery_service import DeliveryService
            svc = DeliveryService(self.session)
            await svc.post_delivery(doc_id, req.action_by, skip_check=True)
        elif req.document_type == ApprovalDocType.INVOICE:
            from api.app.services.invoice_service import InvoiceService
            from api.app.schemas.invoice import InvoiceUpdateStatus
            svc = InvoiceService(self.session)
            await svc.update_status(doc_id, InvoiceUpdateStatus(status=InvoiceStatus.POSTED), req.action_by, skip_approval=True)

    async def _trigger_document_rejection(self, req: ApprovalRequest):
        doc_id = uuid.UUID(req.document_ref_id)
        if req.document_type == ApprovalDocType.SALES_ORDER:
            from api.app.models.sales import SalesOrder
            doc = await self.session.get(SalesOrder, doc_id)
            if doc: doc.status = OrderStatus.REJECTED
        elif req.document_type == ApprovalDocType.DELIVERY:
            from api.app.models.delivery import DeliveryNote
            doc = await self.session.get(DeliveryNote, doc_id)
            if doc: doc.status = DeliveryStatus.REJECTED
        elif req.document_type == ApprovalDocType.INVOICE:
            from api.app.models.invoice import SalesInvoice
            doc = await self.session.get(SalesInvoice, doc_id)
            if doc: doc.status = InvoiceStatus.REJECTED
        await self.session.flush()

    async def get_pending_requests(self, company_id: uuid.UUID) -> List[ApprovalRequest]:
        return await self.repo.get_pending_requests(company_id)