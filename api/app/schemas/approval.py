from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
import uuid
from api.app.models.approval import ApprovalDocType, ApprovalStatus


class RuleBase(BaseModel):
    document_type: ApprovalDocType
    min_amount: float = 0.0
    required_role_id: uuid.UUID

class RuleCreate(RuleBase):
    pass

class RuleUpdate(BaseModel):
    document_type: Optional[ApprovalDocType] = None
    min_amount: Optional[float] = None
    required_role_id: Optional[uuid.UUID] = None
    
class RuleResponse(RuleBase):
    id: uuid.UUID
    role_name: Optional[str] = None
    class Config:
        from_attributes = True

class ApprovalAction(BaseModel):
    action: str # "approve" or "reject"
    reason: Optional[str] = None

class RequestResponse(BaseModel):
    id: uuid.UUID
    document_type: ApprovalDocType
    document_ref_id: str
    status: ApprovalStatus
    min_amount_trigger: float
    requester_name: Optional[str] = None
    created_at: datetime
    class Config:
        from_attributes = True