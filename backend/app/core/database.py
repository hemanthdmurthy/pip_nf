from collections.abc import AsyncGenerator
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase
from app.core.config import settings

# If local simulation is active, fallback to an in-memory asynchronous SQLite database.
# Otherwise, connect to the primary PostgreSQL container via asyncpg.
db_url = settings.DATABASE_URL
if settings.MOCK_SERVICES:
    db_url = "sqlite+aiosqlite:///:memory:"

# Create async engine with standard connection settings
engine = create_async_engine(
    db_url,
    echo=True,  # Log SQL queries for transparency
    future=True,
)

# Set up an async sessionmaker for handling requests
SessionLocal = async_sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

async_session_maker = SessionLocal


# Declarative base class for models
class Base(DeclarativeBase):
    pass

# Dependency generator to retrieve DB sessions with exception safety
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with SessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
