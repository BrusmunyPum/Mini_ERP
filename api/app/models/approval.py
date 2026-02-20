import uuid
from datetime import datetime
from enum import Enum
from sqlalchemy import String, ForeignKey, Float, Text, DateTime, Enum as SQLAREnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
from api.app.core.database import Base

class ApprovalDocType(str, Enum):
    SALES_ORDER = "sales_order"
    DELIVERY = "delivery"
    INVOICE = "invoice"

class ApprovalStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"

class ApprovalRule(Base):
    __tablename__ = "approval_rules"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    company_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("companies.id"), nullable=False, index=True)
    
    document_type: Mapped[ApprovalDocType] = mapped_column(SQLAREnum(ApprovalDocType), index=True)
    min_amount: Mapped[float] = mapped_column(Float, default=0.0) # 0 = All docs of this type
    
    # Who must approve?
    required_role_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("roles.id"), nullable=False)
    
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    role: Mapped["api.app.models.rbac.Role"] = relationship("Role", lazy="selectin")

class ApprovalRequest(Base):
    __tablename__ = "approval_requests"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    company_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("companies.id"), nullable=False)
    
    rule_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("approval_rules.id"), nullable=False)
    
    document_type: Mapped[ApprovalDocType] = mapped_column(SQLAREnum(ApprovalDocType), index=True)
    document_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("sales_orders.id"), nullable=True) # Loose FK logic handled in code
    # Note: Real loose FKs are hard in SQLA without multiple columns. 
    # For MVP, we store the UUID string in document_ref if we want generic, 
    # or separate columns. Let's keep it generic ID string for flexibility.
    document_ref_id: Mapped[str] = mapped_column(String, index=True)
    
    status: Mapped[ApprovalStatus] = mapped_column(SQLAREnum(ApprovalStatus), default=ApprovalStatus.PENDING, index=True)
    
    requested_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    
    # Audit trail of the decision
    action_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), nullable=True)
    action_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    rejection_reason: Mapped[str] = mapped_column(Text, nullable=True)

    rule: Mapped["ApprovalRule"] = relationship("ApprovalRule", lazy="selectin")
    requester: Mapped["api.app.models.user.User"] = relationship("User", foreign_keys=[requested_by], lazy="selectin")
    actor: Mapped["api.app.models.user.User"] = relationship("User", foreign_keys=[action_by], lazy="selectin")
    
    @property
    def min_amount_trigger(self) -> float:
        # Pydantic reads this property to fill 'min_amount_trigger' in schema
        return self.rule.min_amount if self.rule else 0.0

    @property
    def requester_name(self) -> str:
        # Pydantic reads this property to fill 'requester_name' in schema
        return self.requester.full_name if self.requester else "Unknown"