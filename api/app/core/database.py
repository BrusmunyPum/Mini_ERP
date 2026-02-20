from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase
from api.app.core.config import settings

# 1. Engine
# echo=True is enabled for dev to see SQL queries. Disable in prod.
engine = create_async_engine(
    str(settings.SQLALCHEMY_DATABASE_URI),
    echo=True,
    future=True,
    pool_pre_ping=True  # Auto-reconnect if DB connection drops
)

# 2. Session Factory
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False
)

# 3. Base Model
class Base(DeclarativeBase):
    pass

# 4. Dependency
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency to yield database sessions.
    Usage in route: db: AsyncSession = Depends(get_db)
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()