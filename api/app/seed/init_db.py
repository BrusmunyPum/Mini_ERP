import asyncio
from sqlalchemy import select
from api.app.core.database import AsyncSessionLocal
from api.app.models.rbac import Role, Permission
from api.app.models.master import ItemType

async def init_db():
    async with AsyncSessionLocal() as session:
        # 1. Create Permissions
        # We add all the permissions needed for the new modules here
        perms = [
            # System
            "dashboard:view",
            # User Management
            "user:read", "user:write", 
            "role:read", "role:write",
            # Company & Master Data
            "company:read", "company:write",
            # Inventory
            "item:read", "item:write",
            # Sales
            "quote:read", "quote:write",
            # Delivery
            "delivery:read", "delivery:write",
            # Invoice & Payments
            "invoice:read", "invoice:write"
        ]
        
        db_perms = []
        for slug in perms:
            result = await session.execute(select(Permission).where(Permission.slug == slug))
            p = result.scalar_one_or_none()
            if not p:
                p = Permission(slug=slug, description=f"Access to {slug}")
                session.add(p)
            db_perms.append(p)
        
        # 2. Create Admin Role
        result = await session.execute(select(Role).where(Role.name == "Admin"))
        admin_role = result.scalar_one_or_none()
        if not admin_role:
            admin_role = Role(name="Admin", description="Super Administrator")
            session.add(admin_role)
        
        # Assign ALL permissions to Admin
        # (In a real app, you might want to be more selective, but for Admin, this is fine)
        admin_role.permissions = db_perms

        # 3. Create Item Types (Master Data)
        # These are required for the Product Form dropdown
        item_types = [
            {"name": "Storable Product", "code": "PRODUCT"},
            {"name": "Service", "code": "SERVICE"},
            {"name": "Consumable", "code": "CONSUMABLE"}
        ]
        
        for it in item_types:
            result = await session.execute(select(ItemType).where(ItemType.code == it["code"]))
            existing = result.scalar_one_or_none()
            if not existing:
                new_type = ItemType(name=it["name"], code=it["code"])
                session.add(new_type)
        
        await session.commit()
        print("Seed data initialized.")

if __name__ == "__main__":
    asyncio.run(init_db())