from fastapi import APIRouter
from api.app.api.v1.endpoints import (
    health, 
    auth, 
    company, 
    master, 
    inventory, 
    admin, 
    customer, 
    sales, 
    users, 
    delivery, 
    invoice, 
    payment, 
    approval, 
    report
)

api_router = APIRouter()

# System & Auth
api_router.include_router(health.router, tags=["System"])
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(users.router, prefix="/users", tags=["User Management"])
api_router.include_router(admin.router, prefix="/admin", tags=["Administration"])

# Setup
api_router.include_router(company.router, prefix="/company", tags=["Company Setup"])
api_router.include_router(master.router, prefix="/master", tags=["Master Data"])

# Core Modules (Pluralized for REST Standard)
api_router.include_router(inventory.router, prefix="/inventory", tags=["Inventory"])
api_router.include_router(customer.router, prefix="/customers", tags=["Customers"]) 
api_router.include_router(sales.router, prefix="/sales", tags=["Sales"])
api_router.include_router(delivery.router, prefix="/deliveries", tags=["Delivery"]) 
api_router.include_router(invoice.router, prefix="/invoices", tags=["Invoices"])   
api_router.include_router(payment.router, prefix="/payments", tags=["Payments"])   
api_router.include_router(approval.router, prefix="/approvals", tags=["Approvals"]) 
api_router.include_router(report.router, prefix="/reports", tags=["Reporting"])     