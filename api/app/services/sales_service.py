import uuid
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException

from api.app.repositories.sales_repository import SalesRepository
from api.app.services.audit_service import AuditService
from api.app.models.sales import SalesQuote, SalesQuoteLine, QuoteStatus, SalesOrder, SalesOrderLine, OrderStatus
from api.app.models.inventory import Item
from api.app.models.master import Tax
from api.app.schemas.sales import QuoteCreate, QuoteUpdateStatus, OrderCreate, OrderUpdateStatus
from api.app.models.approval import ApprovalDocType
from api.app.services.approval_service import ApprovalService

class SalesService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = SalesRepository(session)
        self.audit = AuditService(session)

    # --- QUOTE METHODS ---
    async def create_quote(self, data: QuoteCreate, company_id: uuid.UUID, user_id: uuid.UUID) -> SalesQuote:
        quote = SalesQuote(
            company_id=company_id,
            customer_id=data.customer_id,
            date=data.date,
            valid_until=data.valid_until,
            notes=data.notes,
            created_by=user_id,
            status=QuoteStatus.DRAFT,
            quote_number=f"QT-{uuid.uuid4().hex[:6].upper()}" 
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
            
            db_lines.append(SalesQuoteLine(
                item_id=item.id,
                description=line.description or item.name,
                quantity=line.quantity,
                unit_price=price,
                discount=line.discount,
                tax_id=tax_id,
                subtotal=line_sub,
                tax_amount=line_tax,
                total=line_total
            ))
            subtotal += line_sub
            tax_total += line_tax
            
        quote.lines = db_lines
        quote.subtotal = subtotal
        quote.tax_total = tax_total
        quote.discount_total = sum(l.discount for l in data.lines)
        quote.grand_total = subtotal - quote.discount_total + tax_total
        
        new_quote = await self.repo.create_quote(quote)
        await self.audit.log("CREATE", "SalesQuote", new_quote.id, user_id=user_id, changes=data.model_dump(mode='json'))
        await self.session.commit()
        return new_quote

    async def get_quotes(self, company_id: uuid.UUID, skip: int, limit: int) -> List[SalesQuote]:
        return await self.repo.get_quotes(company_id, skip, limit)

    async def get_quote(self, quote_id: uuid.UUID) -> SalesQuote:
        quote = await self.repo.get_quote(quote_id)
        if not quote: raise HTTPException(404, "Quote not found")
        return quote

    async def update_status(self, quote_id: uuid.UUID, status_data: QuoteUpdateStatus, user_id: uuid.UUID) -> SalesQuote:
        quote = await self.repo.get_quote(quote_id)
        if not quote: raise HTTPException(404, "Quote not found")
        old = quote.status
        quote.status = status_data.status
        updated = await self.repo.update(quote)
        await self.audit.log("UPDATE_STATUS", "SalesQuote", quote.id, user_id=user_id, changes={"from": old, "to": status_data.status})
        await self.session.commit()
        # FIX: Re-fetch needed if QuoteResponse includes lines
        return await self.repo.get_quote(quote_id)

    async def delete_quote(self, quote_id: uuid.UUID, user_id: uuid.UUID):
        quote = await self.repo.get_quote(quote_id)
        if not quote: raise HTTPException(404, "Quote not found")
        if quote.status != QuoteStatus.DRAFT: raise HTTPException(400, "Only DRAFT quotes can be deleted")
        await self.repo.delete(quote)
        await self.audit.log("DELETE", "SalesQuote", quote_id, user_id=user_id)
        await self.session.commit()

    async def update_quote_content(self, quote_id: uuid.UUID, data: QuoteCreate, user_id: uuid.UUID) -> SalesQuote:
        quote = await self.repo.get_quote(quote_id)
        if not quote: raise HTTPException(404, "Quote not found")
        if quote.status != QuoteStatus.DRAFT: raise HTTPException(400, "Only DRAFT quotes can be edited")
        
        quote.lines = [] 
        
        db_lines = []
        subtotal = 0.0
        tax_total = 0.0
        for line in data.lines:
            item = await self.session.get(Item, line.item_id)
            if not item: continue
            price = line.unit_price if line.unit_price is not None else item.price
            tax_rate = 0.0
            if line.tax_id:
                tax_obj = await self.session.get(Tax, line.tax_id)
                if tax_obj: tax_rate = tax_obj.rate
            elif item.tax_id:
                tax_obj = await self.session.get(Tax, item.tax_id)
                if tax_obj: tax_rate = tax_obj.rate
            
            line_sub = price * line.quantity
            line_tax = (line_sub - line.discount) * (tax_rate / 100.0)
            line_total = (line_sub - line.discount) + line_tax
            
            db_lines.append(SalesQuoteLine(
                item_id=item.id, description=line.description or item.name, quantity=line.quantity,
                unit_price=price, discount=line.discount, tax_id=line.tax_id or item.tax_id,
                subtotal=line_sub, tax_amount=line_tax, total=line_total
            ))
            subtotal += line_sub
            tax_total += line_tax

        quote.lines = db_lines
        quote.subtotal = subtotal
        quote.tax_total = tax_total
        quote.discount_total = sum(l.discount for l in data.lines)
        quote.grand_total = subtotal - quote.discount_total + tax_total
        quote.notes = data.notes
        quote.valid_until = data.valid_until

        await self.repo.update(quote)
        await self.audit.log("UPDATE_CONTENT", "SalesQuote", quote.id, user_id=user_id, changes={"total": quote.grand_total})
        await self.session.commit()
        # FIX: Re-fetch
        return await self.repo.get_quote(quote_id)

    # --- ORDER METHODS ---
    async def create_order(self, data: OrderCreate, company_id: uuid.UUID, user_id: uuid.UUID) -> SalesOrder:
        order = SalesOrder(
            company_id=company_id,
            customer_id=data.customer_id,
            quote_id=data.quote_id,
            date=data.date,
            delivery_date=data.delivery_date,
            notes=data.notes,
            created_by=user_id,
            status=OrderStatus.DRAFT,
            order_number=f"SO-{uuid.uuid4().hex[:6].upper()}"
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
            
            db_lines.append(SalesOrderLine(
                item_id=item.id,
                description=line.description or item.name,
                quantity=line.quantity,
                unit_price=price,
                discount=line.discount,
                tax_id=tax_id,
                subtotal=line_sub,
                tax_amount=line_tax,
                total=line_total
            ))
            subtotal += line_sub
            tax_total += line_tax
        
        order.lines = db_lines
        order.subtotal = subtotal
        order.tax_total = tax_total
        order.discount_total = sum(l.discount for l in data.lines)
        order.grand_total = subtotal - order.discount_total + tax_total
        
        new_order = await self.repo.create_order(order)
        
        if data.quote_id:
            quote = await self.repo.get_quote(data.quote_id)
            if quote:
                quote.status = QuoteStatus.CONVERTED
                self.session.add(quote)
        
        await self.audit.log("CREATE", "SalesOrder", new_order.id, user_id=user_id, changes=data.model_dump(mode='json'))
        await self.session.commit()
        return new_order

    async def get_orders(self, company_id: uuid.UUID, skip: int, limit: int) -> List[SalesOrder]:
        return await self.repo.get_orders(company_id, skip, limit)

    async def get_order(self, order_id: uuid.UUID) -> SalesOrder:
        order = await self.repo.get_order(order_id)
        if not order: raise HTTPException(404, "Order not found")
        return order
    
    async def update_order_content(self, order_id: uuid.UUID, data: OrderCreate, user_id: uuid.UUID) -> SalesOrder:
        order = await self.repo.get_order(order_id)
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")
        
        if order.status != OrderStatus.DRAFT:
            raise HTTPException(
                status_code=400, 
                detail=f"Cannot edit Order in '{order.status}' status. Only DRAFT orders can be edited."
            )

        order.lines = []
        db_lines = []
        subtotal = 0.0
        tax_total = 0.0
        
        for line in data.lines:
            item = await self.session.get(Item, line.item_id)
            if not item: continue
            price = line.unit_price if line.unit_price is not None else item.price
            tax_rate = 0.0
            tax_id = line.tax_id if line.tax_id else item.tax_id
            if tax_id:
                tax_obj = await self.session.get(Tax, tax_id)
                if tax_obj: tax_rate = tax_obj.rate
            
            line_sub = price * line.quantity
            line_tax = (line_sub - line.discount) * (tax_rate / 100.0)
            line_total = (line_sub - line.discount) + line_tax
            
            db_lines.append(SalesOrderLine(
                item_id=item.id, description=line.description or item.name, quantity=line.quantity,
                unit_price=price, discount=line.discount, tax_id=tax_id,
                subtotal=line_sub, tax_amount=line_tax, total=line_total
            ))
            subtotal += line_sub
            tax_total += line_tax
        
        order.lines = db_lines
        order.subtotal = subtotal
        order.tax_total = tax_total
        order.discount_total = sum(l.discount for l in data.lines)
        order.grand_total = subtotal - order.discount_total + tax_total
        
        order.customer_id = data.customer_id
        order.date = data.date
        order.delivery_date = data.delivery_date
        order.notes = data.notes
        
        await self.repo.update(order)
        
        await self.audit.log("UPDATE_CONTENT", "SalesOrder", order.id, user_id=user_id, changes={"new_total": order.grand_total, "lines_count": len(db_lines)})
        await self.session.commit()
        
        # FIX: Re-fetch full object
        return await self.repo.get_order(order_id)


    async def delete_order(self, order_id: uuid.UUID, user_id: uuid.UUID):
        order = await self.repo.get_order(order_id)
        if not order: raise HTTPException(404, "Order not found")
        if order.status != OrderStatus.DRAFT:
            raise HTTPException(400, f"Cannot delete Order in '{order.status}' status.")
        await self.repo.delete(order)
        await self.audit.log("DELETE", "SalesOrder", order_id, user_id=user_id)
        await self.session.commit()
        
    async def update_order_status(
        self, 
        order_id: uuid.UUID, 
        status_data: OrderUpdateStatus, 
        user_id: uuid.UUID,
        skip_approval: bool = False
    ) -> SalesOrder:
        order = await self.repo.get_order(order_id)
        if not order: raise HTTPException(404, "Order not found")
        
        # Approval Hook
        if status_data.status == OrderStatus.CONFIRMED and not skip_approval:
            # Import strictly inside method to avoid circular dependency
            from api.app.services.approval_service import ApprovalService
            from api.app.models.approval import ApprovalDocType
            
            approval_svc = ApprovalService(self.session)
            needs_approval = await approval_svc.check_and_request_approval(
                ApprovalDocType.SALES_ORDER, 
                order.id, 
                order.grand_total, 
                order.company_id, 
                user_id
            )
            if needs_approval:
                order.status = OrderStatus.PENDING_APPROVAL
                await self.repo.update(order)
                await self.session.commit()
                # FIX: Re-fetch full order to avoid Greenlet error
                return await self.repo.get_order(order.id)

        old = order.status
        order.status = status_data.status
        await self.repo.update(order)
        
        await self.audit.log(
            "UPDATE_STATUS", "SalesOrder", order.id, user_id=user_id, 
            changes={"from": old, "to": status_data.status}
        )
        await self.session.commit()
        
        # FIX: Re-fetch full order to avoid Greenlet error
        return await self.repo.get_order(order.id)