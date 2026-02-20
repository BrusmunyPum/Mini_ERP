from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
import uuid

from api.app.core.database import get_db
from api.app.core.permissions import get_current_user
from api.app.models.user import User
from api.app.schemas.master import (
    UnitCreate, UnitUpdate, TaxCreate, TaxUpdate, 
    SequenceCreate, SequenceUpdate, MasterResponse, SequenceResponse,
    ItemTypeCreate, ItemTypeUpdate # Add ItemTypeUpdate
)
from api.app.schemas.response import StandardResponse
from api.app.services.master_service import MasterService

router = APIRouter()

# --- UNITS ---
@router.post("/units", response_model=StandardResponse[MasterResponse])
async def create_unit(data: UnitCreate, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    service = MasterService(db)
    unit = await service.create_unit(data, user.id)
    return StandardResponse(success=True, message="Unit created", data=unit)

@router.get("/units", response_model=StandardResponse[List[MasterResponse]])
async def list_units(db: AsyncSession = Depends(get_db)):
    service = MasterService(db)
    units = await service.get_units()
    return StandardResponse(success=True, message="Units fetched", data=units)

@router.put("/units/{id}", response_model=StandardResponse[MasterResponse])
async def update_unit(id: uuid.UUID, data: UnitUpdate, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    service = MasterService(db)
    unit = await service.update_unit(id, data, user.id)
    return StandardResponse(success=True, message="Unit updated", data=unit)

@router.delete("/units/{id}", response_model=StandardResponse[None])
async def delete_unit(id: uuid.UUID, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    service = MasterService(db)
    await service.delete_unit(id, user.id)
    return StandardResponse(success=True, message="Unit deleted", data=None)

@router.get("/units/{id}", response_model=StandardResponse[MasterResponse])
async def get_unit(id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    service = MasterService(db)
    unit = await service.get_unit(id)
    return StandardResponse(success=True, message="Unit details", data=unit)

# --- TAXES ---
@router.post("/taxes", response_model=StandardResponse[MasterResponse])
async def create_tax(data: TaxCreate, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    service = MasterService(db)
    tax = await service.create_tax(data, user.id)
    return StandardResponse(success=True, message="Tax created", data=tax)

@router.get("/taxes", response_model=StandardResponse[List[MasterResponse]])
async def list_taxes(db: AsyncSession = Depends(get_db)):
    service = MasterService(db)
    taxes = await service.get_taxes()
    return StandardResponse(success=True, message="Taxes fetched", data=taxes)

@router.put("/taxes/{id}", response_model=StandardResponse[MasterResponse])
async def update_tax(id: uuid.UUID, data: TaxUpdate, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    service = MasterService(db)
    tax = await service.update_tax(id, data, user.id)
    return StandardResponse(success=True, message="Tax updated", data=tax)

@router.delete("/taxes/{id}", response_model=StandardResponse[None])
async def delete_tax(id: uuid.UUID, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    service = MasterService(db)
    await service.delete_tax(id, user.id)
    return StandardResponse(success=True, message="Tax deleted", data=None)

@router.get("/taxes/{id}", response_model=StandardResponse[MasterResponse])
async def get_tax(id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    service = MasterService(db)
    tax = await service.get_tax(id)
    return StandardResponse(success=True, message="Tax details", data=tax)

# --- SEQUENCES ---
@router.post("/sequences", response_model=StandardResponse[SequenceResponse])
async def create_sequence(data: SequenceCreate, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    service = MasterService(db)
    seq = await service.create_sequence(data, user.id)
    return StandardResponse(success=True, message="Sequence created", data=seq)

@router.get("/sequences", response_model=StandardResponse[List[SequenceResponse]])
async def list_sequences(db: AsyncSession = Depends(get_db)):
    service = MasterService(db)
    seqs = await service.get_sequences()
    return StandardResponse(success=True, message="Sequences fetched", data=seqs)

@router.put("/sequences/{id}", response_model=StandardResponse[SequenceResponse])
async def update_sequence(id: uuid.UUID, data: SequenceUpdate, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    service = MasterService(db)
    seq = await service.update_sequence(id, data, user.id)
    return StandardResponse(success=True, message="Sequence updated", data=seq)

@router.delete("/sequences/{id}", response_model=StandardResponse[None])
async def delete_sequence(id: uuid.UUID, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    service = MasterService(db)
    await service.delete_sequence(id, user.id)
    return StandardResponse(success=True, message="Sequence deleted", data=None)

@router.get("/sequences/{id}", response_model=StandardResponse[SequenceResponse])
async def get_sequence(id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    service = MasterService(db)
    seq = await service.get_sequence(id)
    return StandardResponse(success=True, message="Sequence details", data=seq)

# --- ITEM TYPES (Enhanced) ---
@router.post("/item-types", response_model=StandardResponse[MasterResponse])
async def create_item_type(data: ItemTypeCreate, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    service = MasterService(db)
    it = await service.create_item_type(data, user.id)
    return StandardResponse(success=True, message="Item Type created", data=it)

@router.get("/item-types", response_model=StandardResponse[List[MasterResponse]])
async def list_item_types(db: AsyncSession = Depends(get_db)):
    service = MasterService(db)
    types = await service.get_item_types()
    return StandardResponse(success=True, message="Item Types fetched", data=types)

@router.put("/item-types/{id}", response_model=StandardResponse[MasterResponse])
async def update_item_type(id: uuid.UUID, data: ItemTypeUpdate, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    service = MasterService(db)
    it = await service.update_item_type(id, data, user.id)
    return StandardResponse(success=True, message="Item Type updated", data=it)

@router.delete("/item-types/{id}", response_model=StandardResponse[None])
async def delete_item_type(id: uuid.UUID, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    service = MasterService(db)
    await service.delete_item_type(id, user.id)
    return StandardResponse(success=True, message="Item Type deleted", data=None)

@router.get("/item-types/{id}", response_model=StandardResponse[MasterResponse])
async def get_item_type(id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    service = MasterService(db)
    it = await service.get_item_type(id)
    return StandardResponse(success=True, message="Item Type details", data=it)