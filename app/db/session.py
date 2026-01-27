# app/db/session.py
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from app.config import DATABASE_URL

# Create async engine using DATABASE_URL from config
async_engine = create_async_engine(DATABASE_URL, echo=True)

# Create session factory
AsyncSessionLocal = sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False
)

# Session factory for dependency injection
def async_session():
    return AsyncSessionLocal()

async def get_db():
    """Dependency for getting database session"""
    async with AsyncSessionLocal() as session:
        yield session