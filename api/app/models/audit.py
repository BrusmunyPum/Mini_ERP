import uuid
from datetime import datetime
from sqlalchemy import String, ForeignKey, JSON, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
from api.app.core.database import Base

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), nullable=True, index=True)
    
    action: Mapped[str] = mapped_column(String, index=True) # e.g., "CREATE", "UPDATE", "LOGIN"
    target_type: Mapped[str] = mapped_column(String, index=True) # e.g., "User", "Invoice"
    target_id: Mapped[str] = mapped_column(String, nullable=True) # ID of the entity changed
    
    changes: Mapped[dict] = mapped_column(JSON, nullable=True) # Stores { "before": ..., "after": ... }
    metadata_info: Mapped[dict] = mapped_column(JSON, nullable=True) # Extra info like IP address, User Agent
    
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # Relationship to User (Read-only)
    user: Mapped["User"] = relationship("User")