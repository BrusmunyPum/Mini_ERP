from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime
import uuid

class AuditLogResponse(BaseModel):
    id: uuid.UUID
    action: str
    target_type: str
    target_id: str
    user_id: Optional[uuid.UUID] = None
    changes: Optional[Dict[str, Any]] = None
    created_at: datetime
    class Config:
        from_attributes = True