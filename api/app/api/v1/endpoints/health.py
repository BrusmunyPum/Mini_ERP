import logging
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from api.app.core.database import get_db

router = APIRouter()
logger = logging.getLogger(__name__)

@router.get("/health", status_code=status.HTTP_200_OK)
async def health_check(db: AsyncSession = Depends(get_db)):
    """
    Perform a health check on the API and Database.
    Returns 503 if DB is unreachable.
    """
    try:
        # Simple query to verify DB connectivity
        result = await db.execute(text("SELECT 1"))
        scalar = result.scalar()
        
        return {
            "status": "healthy",
            "component": "api",
            "database": "connected" if scalar == 1 else "error"
        }
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Database connection failed: {str(e)}"
        )