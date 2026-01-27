# tests/conftest.py
import os

os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///:memory:"
os.environ["OPENAI_API_KEY"] = "sk-test-key"

import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

# Now import app modules (after env vars are set)
from app.main import app, get_db
from app.models.incident import Base
from app.db import session as db_session_module

# -----------------------------
# Test database setup
# -----------------------------
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"
test_engine = create_async_engine(TEST_DATABASE_URL, echo=False, future=True)
TestingSessionLocal = sessionmaker(
    bind=test_engine, class_=AsyncSession, expire_on_commit=False
)

# Override get_db dependency
async def override_get_db():
    async with TestingSessionLocal() as session:
        yield session

# Override async_session for background tasks
def override_async_session():
    return TestingSessionLocal()

app.dependency_overrides[get_db] = override_get_db

# -----------------------------
# Create / Drop DB tables for tests
# -----------------------------
@pytest_asyncio.fixture(scope="function", autouse=True)
async def prepare_database():
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # Patch async_session for background tasks
    original_async_session = db_session_module.async_session
    db_session_module.async_session = override_async_session

    yield

    # Restore original
    db_session_module.async_session = original_async_session

    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

# -----------------------------
# Async test client fixture
# -----------------------------
@pytest_asyncio.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac