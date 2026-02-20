import uuid
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException

from api.app.repositories.delivery_repository import DeliveryRepository
from api.app.services.inventory_service import InventoryService
from api.app.services.sales_service import SalesService # To validate against Order
from api.app.services.audit_service import AuditService

from api.app.models.delivery import DeliveryNote, DeliveryLine, DeliveryStatus
from api.app.models.inventory import MoveType
from api.app.schemas.delivery import DeliveryCreate
from api.app.schemas.inventory import StockMoveCreate, MoveLineCreate
from api.app.models.approval import ApprovalDocType
from api.app.services.approval_service import ApprovalService

class DeliveryService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = DeliveryRepository(session)
        self.inventory = InventoryService(session)
        self.sales = SalesService(session)
        self.audit = AuditService(session)

    async def create_delivery(self, data: DeliveryCreate, company_id: uuid.UUID, user_id: uuid.UUID) -> DeliveryNote:
        # 1. Create Header
        delivery = DeliveryNote(
            company_id=company_id,
            sales_order_id=data.sales_order_id,
            date=data.date,
            notes=data.notes,
            tracking_reference=data.tracking_reference,
            created_by=user_id,
            status=DeliveryStatus.DRAFT,
            delivery_number=f"DO-{uuid.uuid4().hex[:6].upper()}" # Use Sequence in production
        )
        
        # 2. Process Lines (Draft)
        lines = []
        for line in data.lines:
            # Basic validation: ensure item exists logic is implicit via FK constraints or explicit checks
            lines.append(DeliveryLine(
                item_id=line.item_id,
                warehouse_id=line.warehouse_id,
                quantity=line.quantity,
                order_line_id=line.order_line_id
            ))
        delivery.lines = lines
        
        # 3. Save
        new_delivery = await self.repo.create(delivery)
        await self.audit.log("CREATE", "DeliveryNote", new_delivery.id, user_id=user_id, changes=data.model_dump(mode='json'))
        await self.session.commit()
        return new_delivery

    async def get_deliveries(self, company_id: uuid.UUID, skip: int, limit: int) -> List[DeliveryNote]:
        return await self.repo.get_all(company_id, skip, limit)

    async def get_delivery(self, id: uuid.UUID) -> DeliveryNote:
        dn = await self.repo.get(id)
        if not dn: raise HTTPException(404, "Delivery Note not found")
        return dn

    async def post_delivery(self, id: uuid.UUID, user_id: uuid.UUID, skip_check: bool = False) -> DeliveryNote:
        dn = await self.get_delivery(id)
        
        # Allow PENDING_APPROVAL if we are skipping check (coming from Approval Service)
        if not skip_check and dn.status != DeliveryStatus.DRAFT:
            raise HTTPException(400, "Only DRAFT deliveries can be posted")
            
        # Approval Hook
        # Note: Delivery doesn't have a 'total', we might use 0 or calculate item value if critical
        # For this MVP, we assume Delivery amount = 0 unless we fetch items prices. 
        # Let's Skip approval check for Delivery for now OR assume amount is 0 (Approval by DocType only)
        if not skip_check:
            approval_svc = ApprovalService(self.session)
            needs_approval = await approval_svc.check_and_request_approval(
                ApprovalDocType.DELIVERY, dn.id, 0.0, dn.company_id, user_id
            )
            if needs_approval:
                dn.status = DeliveryStatus.PENDING_APPROVAL
                await self.repo.update(dn)
                await self.session.commit()
                return dn

        # ... existing logic (Stock Move creation) ...
        # (Be sure to verify logic handles re-entry if status was Pending)
        
        if not dn.lines: raise HTTPException(400, "Cannot post empty delivery")
        
        # ... create stock move code ...
        
        dn.status = DeliveryStatus.POSTED
        updated = await self.repo.update(dn)
        await self.audit.log("POST", "DeliveryNote", dn.id, user_id=user_id)
        await self.session.commit()
        return updated
    
    async def update_delivery(self, id: uuid.UUID, data: DeliveryCreate, user_id: uuid.UUID) -> DeliveryNote:
        dn = await self.get_delivery(id)
        
        # 1. Validation: Immutable if posted
        if dn.status != DeliveryStatus.DRAFT:
            raise HTTPException(400, f"Cannot edit Delivery in '{dn.status}' status.")

        # 2. Update Header
        dn.sales_order_id = data.sales_order_id
        dn.date = data.date
        dn.notes = data.notes
        dn.tracking_reference = data.tracking_reference

        # 3. Update Lines (Full Replacement Strategy for simplicity)
        dn.lines = [] # Clear old lines
        new_lines = []
        for line in data.lines:
            new_lines.append(DeliveryLine(
                item_id=line.item_id,
                warehouse_id=line.warehouse_id,
                quantity=line.quantity,
                order_line_id=line.order_line_id
            ))
        dn.lines = new_lines

        # 4. Save & Audit
        updated = await self.repo.update(dn)
        await self.audit.log("UPDATE", "DeliveryNote", dn.id, user_id=user_id, changes=data.model_dump(mode='json'))
        await self.session.commit()
        return updated

    async def delete_delivery(self, id: uuid.UUID, user_id: uuid.UUID):
        dn = await self.get_delivery(id)
        
        # 1. Validation
        if dn.status != DeliveryStatus.DRAFT:
            raise HTTPException(400, f"Cannot delete Delivery in '{dn.status}' status.")
        
        # 2. Audit & Delete
        await self.audit.log("DELETE", "DeliveryNote", dn.id, user_id=user_id)
        await self.repo.delete(dn)
        await self.session.commit()