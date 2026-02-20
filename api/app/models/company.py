import uuid
from datetime import datetime
from sqlalchemy import String, ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
from api.app.core.database import Base

class Company(Base):
    __tablename__ = "companies"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String, index=True)
    tax_id: Mapped[str] = mapped_column(String, nullable=True)
    address: Mapped[str] = mapped_column(String, nullable=True)
    phone: Mapped[str] = mapped_column(String, nullable=True)
    email: Mapped[str] = mapped_column(String, nullable=True)
    currency: Mapped[str] = mapped_column(String, default="USD")
    
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    
    # Keep lazy="selectin" as good practice
    branches: Mapped[list["Branch"]] = relationship(
        "Branch", 
        back_populates="company", 
        cascade="all, delete-orphan",
        lazy="selectin" 
    )

class Branch(Base):
    __tablename__ = "branches"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    company_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("companies.id"))
    name: Mapped[str] = mapped_column(String, index=True)
    code: Mapped[str] = mapped_column(String, index=True)
    address: Mapped[str] = mapped_column(String, nullable=True)
    
    company: Mapped["Company"] = relationship("Company", back_populates="branches", lazy="selectin")
    
    warehouses: Mapped[list["Warehouse"]] = relationship(
        "Warehouse", 
        back_populates="branch", 
        cascade="all, delete-orphan",
        lazy="selectin"
    )

class Warehouse(Base):
    __tablename__ = "warehouses"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    branch_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("branches.id"))
    name: Mapped[str] = mapped_column(String)
    code: Mapped[str] = mapped_column(String, nullable=True)
    
    branch: Mapped["Branch"] = relationship("Branch", back_populates="warehouses", lazy="selectin")