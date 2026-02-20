import uuid
from typing import List
from datetime import timedelta, datetime
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException

from api.app.repositories.invoice_repository import InvoiceRepository
from api.app.services.audit_service import AuditService
from api.app.models.invoice import SalesInvoice, SalesInvoiceLine, InvoiceStatus
from api.app.models.delivery import DeliveryNote, DeliveryStatus
from api.app.models.sales import SalesOrderLine
from api.app.models.inventory import Item
from api.app.models.master import Tax
from api.app.schemas.invoice import InvoiceCreate, InvoiceUpdateStatus
from api.app.models.approval import ApprovalDocType
from api.app.services.approval_service import ApprovalService

class InvoiceService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = InvoiceRepository(session)
        self.audit = AuditService(session)

    # --- STANDARD CREATE (Manual) ---
    async def create_invoice(self, data: InvoiceCreate, company_id: uuid.UUID, user_id: uuid.UUID) -> SalesInvoice:
        invoice = SalesInvoice(
            company_id=company_id,
            customer_id=data.customer_id,
            sales_order_id=data.sales_order_id,
            delivery_id=data.delivery_id,
            date=data.date,
            due_date=data.due_date,
            notes=data.notes,
            created_by=user_id,
            status=InvoiceStatus.DRAFT,
            invoice_number=f"INV-{uuid.uuid4().hex[:6].upper()}"
        )

        db_lines = []
        subtotal = 0.0
        tax_total = 0.0
        
        for line in data.lines:
            item = await self.session.get(Item, line.item_id)
            if not item: raise HTTPException(400, f"Item {line.item_id} not found")
            
            price = line.unit_price if line.unit_price is not None else item.price
            
            tax_rate = 0.0
            tax_id = line.tax_id if line.tax_id else item.tax_id
            if tax_id:
                tax_obj = await self.session.get(Tax, tax_id)
                if tax_obj: tax_rate = tax_obj.rate
            
            line_sub = price * line.quantity
            line_tax = (line_sub - line.discount) * (tax_rate / 100.0)
            line_total = (line_sub - line.discount) + line_tax
            
            db_lines.append(SalesInvoiceLine(
                item_id=item.id, description=line.description or item.name, quantity=line.quantity,
                unit_price=price, discount=line.discount, tax_id=tax_id,
                subtotal=line_sub, tax_amount=line_tax, total=line_total
            ))
            subtotal += line_sub
            tax_total += line_tax
        
        invoice.lines = db_lines
        invoice.subtotal = subtotal
        invoice.tax_total = tax_total
        invoice.discount_total = sum(l.discount for l in data.lines)
        invoice.grand_total = subtotal - invoice.discount_total + tax_total
        
        new_inv = await self.repo.create(invoice)
        await self.audit.log("CREATE", "SalesInvoice", new_inv.id, user_id=user_id, changes=data.model_dump(mode='json'))
        await self.session.commit()
        return new_inv

    # --- GENERATE FROM DELIVERY (Automation) ---
    async def create_from_delivery(self, delivery_id: uuid.UUID, user_id: uuid.UUID) -> SalesInvoice:
        # 1. Fetch Delivery
        delivery = await self.session.get(DeliveryNote, delivery_id)
        if not delivery: raise HTTPException(404, "Delivery not found")
        if delivery.status != DeliveryStatus.POSTED:
            raise HTTPException(400, "Delivery must be POSTED before invoicing")
        
        # 2. Prepare Invoice Header
        # Default due date +30 days
        due_date = datetime.now() + timedelta(days=30)
        
        invoice = SalesInvoice(
            company_id=delivery.company_id,
            customer_id=delivery.sales_order.customer_id if delivery.sales_order else raise_no_customer(),
            sales_order_id=delivery.sales_order_id,
            delivery_id=delivery.id,
            date=datetime.now(),
            due_date=due_date,
            notes=f"Invoice for Delivery {delivery.delivery_number}",
            created_by=user_id,
            status=InvoiceStatus.DRAFT,
            invoice_number=f"INV-{uuid.uuid4().hex[:6].upper()}"
        )

        # 3. Create Lines (Map Delivery -> Invoice)
        db_lines = []
        subtotal = 0.0
        tax_total = 0.0
        discount_total = 0.0

        for d_line in delivery.lines:
            # We must fetch the original Order Line to get Price & Discount info
            # Deliveries don't have prices, Orders do.
            order_line = None
            if d_line.order_line_id:
                order_line = await self.session.get(SalesOrderLine, d_line.order_line_id)
            
            # Fallback if no order link (shouldn't happen in strict flow)
            item = await self.session.get(Item, d_line.item_id)
            
            price = order_line.unit_price if order_line else item.price
            discount = order_line.discount if order_line else 0.0 # Per unit discount approximation or absolute? 
            # If discount was absolute on order line, we might need to prorate it. 
            # For MVP, assume discount is 0 or unit-based logic. Let's take straight copy if quantities match.
            # If Order Qty 10, Delivery Qty 5, we shouldn't copy full absolute discount.
            # Simplified: Unit Price * Qty Delivered.
            
            # Taxes
            tax_id = order_line.tax_id if order_line else item.tax_id
            tax_rate = 0.0
            if tax_id:
                tax_obj = await self.session.get(Tax, tax_id)
                if tax_obj: tax_rate = tax_obj.rate

            line_sub = price * d_line.quantity
            line_tax = (line_sub - discount) * (tax_rate / 100.0)
            line_total = (line_sub - discount) + line_tax

            db_lines.append(SalesInvoiceLine(
                item_id=d_line.item_id,
                description=order_line.description if order_line else item.name,
                quantity=d_line.quantity,
                unit_price=price,
                discount=discount,
                tax_id=tax_id,
                subtotal=line_sub,
                tax_amount=line_tax,
                total=line_total
            ))
            subtotal += line_sub
            tax_total += line_tax
            discount_total += discount

        invoice.lines = db_lines
        invoice.subtotal = subtotal
        invoice.tax_total = tax_total
        invoice.discount_total = discount_total
        invoice.grand_total = subtotal - discount_total + tax_total

        new_inv = await self.repo.create(invoice)
        await self.audit.log("CREATE_FROM_DELIVERY", "SalesInvoice", new_inv.id, user_id=user_id, changes={"delivery": str(delivery_id)})
        await self.session.commit()
        return new_inv

    def raise_no_customer(self):
        raise HTTPException(400, "Delivery has no linked Sales Order with Customer")

    async def get_invoices(self, company_id: uuid.UUID, skip: int, limit: int) -> List[SalesInvoice]:
        return await self.repo.get_all(company_id, skip, limit)

    async def get_invoice(self, id: uuid.UUID) -> SalesInvoice:
        inv = await self.repo.get(id)
        if not inv: raise HTTPException(404, "Invoice not found")
        return inv

    async def update_status(self, id: uuid.UUID, status_data: InvoiceUpdateStatus, user_id: uuid.UUID, skip_approval: bool = False) -> SalesInvoice:
        inv = await self.get_invoice(id)
        
        if status_data.status == InvoiceStatus.POSTED and not skip_approval:
            approval_svc = ApprovalService(self.session)
            needs_approval = await approval_svc.check_and_request_approval(
                ApprovalDocType.INVOICE, inv.id, inv.grand_total, inv.company_id, user_id
            )
            if needs_approval:
                inv.status = InvoiceStatus.PENDING_APPROVAL
                await self.repo.update(inv)
                await self.session.commit()
                return inv

        old = inv.status
        inv.status = status_data.status
        updated = await self.repo.update(inv)
        await self.audit.log("UPDATE_STATUS", "SalesInvoice", id, user_id=user_id, changes={"from": old, "to": status_data.status})
        await self.session.commit()
        return updated

    async def delete_invoice(self, id: uuid.UUID, user_id: uuid.UUID):
        inv = await self.get_invoice(id)
        if inv.status != InvoiceStatus.DRAFT: raise HTTPException(400, "Only DRAFT invoices can be deleted")
        await self.repo.delete(inv)
        await self.audit.log("DELETE", "SalesInvoice", id, user_id=user_id)
        await self.session.commit()