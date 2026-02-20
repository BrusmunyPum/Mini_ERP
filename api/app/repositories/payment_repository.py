from typing import List, Optional
import uuid
from datetime import datetime, timedelta
from sqlalchemy import select, func, case
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from api.app.models.payment import Payment
from api.app.models.invoice import SalesInvoice, InvoiceStatus
from api.app.models.customer import Customer

class PaymentRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, payment: Payment) -> Payment:
        self.session.add(payment)
        await self.session.flush()
        query = select(Payment).options(
            selectinload(Payment.customer),
            selectinload(Payment.invoice)
        ).where(Payment.id == payment.id)
        return (await self.session.execute(query)).scalar_one()

    async def get_all(self, company_id: uuid.UUID, skip: int = 0, limit: int = 50) -> List[Payment]:
        query = (
            select(Payment)
            .where(Payment.company_id == company_id)
            .order_by(Payment.date.desc())
            .offset(skip)
            .limit(limit)
        )
        return list((await self.session.execute(query)).scalars().all())

    # --- REPORTING: AR AGING ---
    async def get_aging_report(self, company_id: uuid.UUID) -> List[dict]:
        """
        Calculates overdue buckets for all posted/unpaid invoices.
        """
        now = datetime.now()
        
        # Calculate days overdue: (Now - DueDate)
        # We bucket them using SQL CASE statements
        days_overdue = func.extract('day', now - SalesInvoice.due_date)
        
        query = (
            select(
                SalesInvoice.customer_id,
                Customer.name.label("customer_name"),
                # Current (Not due yet or due today)
                func.sum(case((days_overdue <= 0, SalesInvoice.grand_total - SalesInvoice.amount_paid), else_=0)).label("current"),
                # 1-30 Days
                func.sum(case((days_overdue.between(1, 30), SalesInvoice.grand_total - SalesInvoice.amount_paid), else_=0)).label("days_30"),
                # 31-60 Days
                func.sum(case((days_overdue.between(31, 60), SalesInvoice.grand_total - SalesInvoice.amount_paid), else_=0)).label("days_60"),
                # 61-90 Days
                func.sum(case((days_overdue.between(61, 90), SalesInvoice.grand_total - SalesInvoice.amount_paid), else_=0)).label("days_90"),
                # 90+ Days
                func.sum(case((days_overdue > 90, SalesInvoice.grand_total - SalesInvoice.amount_paid), else_=0)).label("days_90_plus"),
                # Total
                func.sum(SalesInvoice.grand_total - SalesInvoice.amount_paid).label("total_due")
            )
            .join(Customer, SalesInvoice.customer_id == Customer.id)
            .where(
                SalesInvoice.company_id == company_id,
                SalesInvoice.status == InvoiceStatus.POSTED,
                # Filter out fully paid invoices logic (grand_total > amount_paid) handled by status check mostly, 
                # but explicit check is safer:
                (SalesInvoice.grand_total - SalesInvoice.amount_paid) > 0.01 
            )
            .group_by(SalesInvoice.customer_id, Customer.name)
        )
        
        result = await self.session.execute(query)
        return result.all()
    
    async def get(self, id: uuid.UUID) -> Optional[Payment]:
        query = select(Payment).options(
            selectinload(Payment.customer),
            selectinload(Payment.invoice)
        ).where(Payment.id == id)
        return (await self.session.execute(query)).scalar_one_or_none()

    async def delete(self, payment: Payment) -> None:
        await self.session.delete(payment)
        await self.session.flush()