from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from api.app.core.database import get_db
from api.app.core.permissions import get_current_user
from api.app.models.user import User
from api.app.services.audit_service import AuditService
from api.app.schemas.audit import AuditLogResponse
from api.app.schemas.response import StandardResponse

router = APIRouter()

@router.get("/audit-logs", response_model=StandardResponse[List[AuditLogResponse]])
async def list_audit_logs(
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user)
):
    service = AuditService(db)
    logs = await service.get_logs(limit)
    return StandardResponse(success=True, message="Audit logs fetched", data=logs)