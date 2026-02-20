import uuid
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException

from api.app.repositories.payment_repository import PaymentRepository
from api.app.repositories.invoice_repository import InvoiceRepository # Reuse
from api.app.repositories.customer_repository import CustomerRepository # Reuse
from api.app.services.audit_service import AuditService
from api.app.models.payment import Payment
from api.app.models.invoice import InvoiceStatus
from api.app.schemas.payment import PaymentCreate, CustomerAgingResponse, AgingBucket

class PaymentService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = PaymentRepository(session)
        self.inv_repo = InvoiceRepository(session)
        self.cust_repo = CustomerRepository(session)
        self.audit = AuditService(session)

    async def create_payment(self, data: PaymentCreate, company_id: uuid.UUID, user_id: uuid.UUID) -> Payment:
        # 1. Init Payment
        payment = Payment(
            company_id=company_id,
            customer_id=data.customer_id,
            invoice_id=data.invoice_id,
            date=data.date,
            amount=data.amount,
            method=data.method,
            reference=data.reference,
            notes=data.notes,
            created_by=user_id,
            payment_number=f"PAY-{uuid.uuid4().hex[:6].upper()}"
        )

        # 2. Logic: Invoice Linking
        if data.invoice_id:
            inv = await self.inv_repo.get(data.invoice_id)
            if not inv: raise HTTPException(404, "Linked Invoice not found")
            if inv.status != InvoiceStatus.POSTED:
                raise HTTPException(400, "Can only pay POSTED invoices")
            
            # Check overpayment
            remaining = inv.grand_total - inv.amount_paid
            if data.amount > (remaining + 0.01): # Tolerance
                raise HTTPException(400, f"Payment amount {data.amount} exceeds due amount {remaining}")

            # Update Invoice
            inv.amount_paid += data.amount
            if inv.amount_paid >= (inv.grand_total - 0.01):
                inv.status = InvoiceStatus.PAID
                
            self.session.add(inv)

        # 3. Logic: Customer Balance
        customer = await self.cust_repo.get(data.customer_id)
        if not customer: raise HTTPException(404, "Customer not found")
        
        # Payment reduces the debt balance
        # (Assuming balance = Amount Owed. If balance = Account Credit, logic flips. 
        # Standard ERP: Positive Balance = Customer Owes Money)
        customer.current_balance -= data.amount
        self.session.add(customer)

        # 4. Save
        new_payment = await self.repo.create(payment)
        
        await self.audit.log("CREATE", "Payment", new_payment.id, user_id=user_id, changes=data.model_dump(mode='json'))
        await self.session.commit()
        
        return new_payment

    async def get_payments(self, company_id: uuid.UUID, skip: int, limit: int) -> List[Payment]:
        return await self.repo.get_all(company_id, skip, limit)
    
    async def get_payment(self, id: uuid.UUID) -> Payment:
        payment = await self.repo.get(id)
        if not payment: raise HTTPException(404, "Payment not found")
        return payment

    async def delete_payment(self, id: uuid.UUID, user_id: uuid.UUID):
        # 1. Fetch Payment
        payment = await self.repo.get(id)
        if not payment: raise HTTPException(404, "Payment not found")

        # 2. Reverse Customer Balance (Debt goes back UP)
        customer = await self.cust_repo.get(payment.customer_id)
        if customer:
            customer.current_balance += payment.amount
            self.session.add(customer)

        # 3. Reverse Invoice Status
        if payment.invoice_id:
            inv = await self.inv_repo.get(payment.invoice_id)
            if inv:
                inv.amount_paid -= payment.amount
                # If invoice was marked PAID, but we removed money, it might not be PAID anymore
                # Tolerance check for float math
                if inv.amount_paid < (inv.grand_total - 0.01):
                    inv.status = InvoiceStatus.POSTED
                self.session.add(inv)

        # 4. Audit & Delete
        await self.audit.log(
            "DELETE", "Payment", id, user_id=user_id, 
            changes={"amount": payment.amount, "invoice_id": str(payment.invoice_id)}
        )
        await self.repo.delete(payment)
        await self.session.commit()

    async def get_aging_report(self, company_id: uuid.UUID) -> List[CustomerAgingResponse]:
        rows = await self.repo.get_aging_report(company_id)
        
        report = []
        for row in rows:
            buckets = [
                AgingBucket(range="Current", amount=row.current or 0.0, invoice_count=0),
                AgingBucket(range="1-30 Days", amount=row.days_30 or 0.0, invoice_count=0),
                AgingBucket(range="31-60 Days", amount=row.days_60 or 0.0, invoice_count=0),
                AgingBucket(range="61-90 Days", amount=row.days_90 or 0.0, invoice_count=0),
                AgingBucket(range="90+ Days", amount=row.days_90_plus or 0.0, invoice_count=0),
            ]
            
            report.append(CustomerAgingResponse(
                customer_id=row.customer_id,
                customer_name=row.customer_name,
                total_due=row.total_due,
                buckets=buckets
            ))
            
        return report