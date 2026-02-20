from pydantic import BaseModel
from typing import Optional
import uuid

# --- UNITS & TAXES ---
class UnitCreate(BaseModel):
    name: str
    code: str

class UnitUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None

class TaxCreate(BaseModel):
    name: str
    rate: float
    code: str

class TaxUpdate(BaseModel):
    name: Optional[str] = None
    rate: Optional[float] = None
    code: Optional[str] = None
    
class ItemTypeCreate(BaseModel):
    name: str
    code: str

class ItemTypeUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None

class MasterResponse(BaseModel):
    id: uuid.UUID
    name: Optional[str] = None
    code: Optional[str] = None
    rate: Optional[float] = None
    class Config:
        from_attributes = True

# --- SEQUENCES ---
class SequenceBase(BaseModel):
    entity_type: str
    prefix: str
    padding: int = 5
    branch_id: Optional[uuid.UUID] = None

class SequenceCreate(SequenceBase):
    pass

class SequenceUpdate(BaseModel):
    prefix: Optional[str] = None
    padding: Optional[int] = None
    next_number: Optional[int] = None # Dangerous to edit but possible for reset

class SequenceResponse(SequenceBase):
    id: uuid.UUID
    next_number: int
    class Config:
        from_attributes = True