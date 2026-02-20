import uuid
from sqlalchemy import String, Float, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from api.app.core.database import Base

class Unit(Base):
    __tablename__ = "units"
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String, unique=True, index=True) # e.g. "Piece"
    code: Mapped[str] = mapped_column(String, unique=True, index=True) # e.g. "PCS"

class Tax(Base):
    __tablename__ = "taxes"
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String) # e.g. "VAT 10%"
    rate: Mapped[float] = mapped_column(Float) # e.g. 10.0
    code: Mapped[str] = mapped_column(String, unique=True) # e.g. "VAT10"

class Sequence(Base):
    __tablename__ = "sequences"
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    entity_type: Mapped[str] = mapped_column(String, index=True) # e.g. "INVOICE", "ORDER"
    prefix: Mapped[str] = mapped_column(String) # e.g. "INV-"
    next_number: Mapped[int] = mapped_column(Integer, default=1)
    padding: Mapped[int] = mapped_column(Integer, default=5) # e.g. 00001
    
    # Optional: Sequence per Branch
    branch_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("branches.id"), nullable=True)
    
class ItemType(Base):
    __tablename__ = "item_types"
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String, unique=True, index=True) # e.g. "Product"
    code: Mapped[str] = mapped_column(String, unique=True, index=True) # e.g. "PRODUCT"