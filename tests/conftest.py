import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from app.main import app
from app.models.incident import Base
from app.db.session import async_engine

# -----------------------------
# Create / Drop DB tables for tests
# -----------------------------
@pytest_asyncio.fixture(scope="function", autouse=True)
async def prepare_database():
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

# -----------------------------
# Async test client fixture
# -----------------------------
@pytest_asyncio.fixture
async def client():
    transport = ASGITransport(app=app)  # Correct way for httpx to talk to FastAPI
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
