from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

DATABASE_URL = "postgresql+asyncpg://thitami@localhost/ai_incidents"

# Engine and async sessionmaker
engine = create_async_engine(DATABASE_URL, echo=True)
async_session = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

# Dependency for FastAPI
async def get_async_session() -> AsyncSession:
    async with async_session() as session:
        yield session
