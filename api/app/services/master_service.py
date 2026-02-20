from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
import uuid
from fastapi import HTTPException

from api.app.models.master import Unit, Tax, Sequence, ItemType
from api.app.schemas.master import (
    UnitCreate, UnitUpdate,
    TaxCreate, TaxUpdate,
    SequenceCreate, SequenceUpdate,
    ItemTypeCreate, ItemTypeUpdate # Add ItemTypeUpdate
)
from api.app.services.audit_service import AuditService

class MasterService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.audit = AuditService(session)

    # --- UNIT ---
    async def create_unit(self, data: UnitCreate, user_id: uuid.UUID) -> Unit:
        unit = Unit(**data.model_dump())
        self.session.add(unit)
        await self.session.flush()
        await self.audit.log("CREATE", "Unit", unit.id, user_id=user_id, changes=data.model_dump())
        await self.session.commit()
        return unit

    async def get_units(self) -> List[Unit]:
        return list((await self.session.execute(select(Unit))).scalars().all())

    async def update_unit(self, id: uuid.UUID, data: UnitUpdate, user_id: uuid.UUID) -> Unit:
        unit = await self.session.get(Unit, id)
        if not unit: raise HTTPException(404, "Unit not found")
        for k, v in data.model_dump(exclude_unset=True).items(): setattr(unit, k, v)
        await self.audit.log("UPDATE", "Unit", id, user_id=user_id, changes=data.model_dump(exclude_unset=True))
        await self.session.commit()
        await self.session.refresh(unit)
        return unit

    async def delete_unit(self, id: uuid.UUID, user_id: uuid.UUID):
        unit = await self.session.get(Unit, id)
        if not unit: raise HTTPException(404, "Unit not found")
        await self.session.delete(unit)
        await self.audit.log("DELETE", "Unit", id, user_id=user_id)
        await self.session.commit()
        
    async def get_unit(self, id: uuid.UUID) -> Unit:
        unit = await self.session.get(Unit, id)
        if not unit: raise HTTPException(404, "Unit not found")
        return unit

    # --- TAX ---
    async def create_tax(self, data: TaxCreate, user_id: uuid.UUID) -> Tax:
        tax = Tax(**data.model_dump())
        self.session.add(tax)
        await self.session.flush()
        await self.audit.log("CREATE", "Tax", tax.id, user_id=user_id, changes=data.model_dump())
        await self.session.commit()
        return tax

    async def get_taxes(self) -> List[Tax]:
        return list((await self.session.execute(select(Tax))).scalars().all())

    async def update_tax(self, id: uuid.UUID, data: TaxUpdate, user_id: uuid.UUID) -> Tax:
        tax = await self.session.get(Tax, id)
        if not tax: raise HTTPException(404, "Tax not found")
        for k, v in data.model_dump(exclude_unset=True).items(): setattr(tax, k, v)
        await self.audit.log("UPDATE", "Tax", id, user_id=user_id, changes=data.model_dump(exclude_unset=True))
        await self.session.commit()
        await self.session.refresh(tax)
        return tax

    async def delete_tax(self, id: uuid.UUID, user_id: uuid.UUID):
        tax = await self.session.get(Tax, id)
        if not tax: raise HTTPException(404, "Tax not found")
        await self.session.delete(tax)
        await self.audit.log("DELETE", "Tax", id, user_id=user_id)
        await self.session.commit()

    async def get_tax(self, id: uuid.UUID) -> Tax:
        tax = await self.session.get(Tax, id)
        if not tax: raise HTTPException(404, "Tax not found")
        return tax

    # --- SEQUENCE ---
    async def create_sequence(self, data: SequenceCreate, user_id: uuid.UUID) -> Sequence:
        seq = Sequence(**data.model_dump())
        self.session.add(seq)
        await self.session.flush()
        await self.audit.log("CREATE", "Sequence", seq.id, user_id=user_id, changes=data.model_dump(mode='json'))
        await self.session.commit()
        return seq

    async def get_sequences(self) -> List[Sequence]:
        return list((await self.session.execute(select(Sequence))).scalars().all())

    async def update_sequence(self, id: uuid.UUID, data: SequenceUpdate, user_id: uuid.UUID) -> Sequence:
        seq = await self.session.get(Sequence, id)
        if not seq: raise HTTPException(404, "Sequence not found")
        for k, v in data.model_dump(exclude_unset=True).items(): setattr(seq, k, v)
        await self.audit.log("UPDATE", "Sequence", id, user_id=user_id, changes=data.model_dump(exclude_unset=True))
        await self.session.commit()
        await self.session.refresh(seq)
        return seq

    async def delete_sequence(self, id: uuid.UUID, user_id: uuid.UUID):
        seq = await self.session.get(Sequence, id)
        if not seq: raise HTTPException(404, "Sequence not found")
        await self.session.delete(seq)
        await self.audit.log("DELETE", "Sequence", id, user_id=user_id)
        await self.session.commit()

    async def get_sequence(self, id: uuid.UUID) -> Sequence:
        seq = await self.session.get(Sequence, id)
        if not seq: raise HTTPException(404, "Sequence not found")
        return seq

    # --- ITEM TYPE METHODS ---
    
    async def create_item_type(self, data: ItemTypeCreate, user_id: uuid.UUID) -> ItemType:
        it = ItemType(**data.model_dump())
        self.session.add(it)
        await self.session.flush()
        await self.audit.log("CREATE", "ItemType", it.id, user_id=user_id, changes=data.model_dump())
        await self.session.commit()
        return it

    async def get_item_types(self) -> List[ItemType]:
        return list((await self.session.execute(select(ItemType))).scalars().all())

    # --- NEW CRUD METHODS FOR ITEM TYPE ---
    async def get_item_type(self, id: uuid.UUID) -> ItemType:
        it = await self.session.get(ItemType, id)
        if not it: raise HTTPException(404, "Item Type not found")
        return it

    async def update_item_type(self, id: uuid.UUID, data: ItemTypeUpdate, user_id: uuid.UUID) -> ItemType:
        it = await self.get_item_type(id)
        for k, v in data.model_dump(exclude_unset=True).items(): setattr(it, k, v)
        await self.audit.log("UPDATE", "ItemType", id, user_id=user_id, changes=data.model_dump(exclude_unset=True))
        await self.session.commit()
        await self.session.refresh(it)
        return it

    async def delete_item_type(self, id: uuid.UUID, user_id: uuid.UUID):
        it = await self.get_item_type(id)
        await self.session.delete(it)
        await self.audit.log("DELETE", "ItemType", id, user_id=user_id)
        await self.session.commit()