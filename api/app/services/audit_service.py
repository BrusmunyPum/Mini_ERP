import logging
import uuid
from typing import Any, Optional, Dict
from sqlalchemy.ext.asyncio import AsyncSession
from api.app.models.audit import AuditLog
from sqlalchemy import select, desc
from typing import List


logger = logging.getLogger(__name__)

class AuditService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def log(
        self,
        action: str,
        target_type: str,
        target_id: str | uuid.UUID,
        user_id: Optional[uuid.UUID] = None,
        changes: Optional[Dict[str, Any]] = None,
        meta: Optional[Dict[str, Any]] = None
    ):
        """
        Records an action in the audit log.
        """
        try:
            log_entry = AuditLog(
                user_id=user_id,
                action=action.upper(),
                target_type=target_type,
                target_id=str(target_id),
                changes=changes,
                metadata_info=meta
            )
            self.session.add(log_entry)
            # We assume the caller handles the commit, or we flush here to ensure ID generation
            # but usually, audit logs are part of the main transaction.
            # If you want audit logs to persist even if the main transaction fails, 
            # you would need a separate DB session, but for now, we keep it atomic.
            await self.session.flush() 
        except Exception as e:
            # Audit logging should never break the app flow
            logger.error(f"Failed to create audit log: {str(e)}")
    
    # --- NEW METHOD ---
    async def get_logs(self, limit: int = 100) -> List[AuditLog]:
        query = select(AuditLog).order_by(desc(AuditLog.created_at)).limit(limit)
        result = await self.session.execute(query)
        return list(result.scalars().all())