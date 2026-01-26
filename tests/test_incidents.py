# tests/test_incidents.py
import pytest
import pytest_asyncio
import asyncio
from unittest.mock import patch, AsyncMock
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from app.main import app, get_db
from app.models.incident import Base
from app.db import session as db_session_module

# -------------------------
# In-memory SQLite for async tests
# -------------------------
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

engine = create_async_engine(TEST_DATABASE_URL, echo=False, future=True)
TestingSessionLocal = sessionmaker(
    bind=engine, class_=AsyncSession, expire_on_commit=False
)

pytestmark = pytest.mark.asyncio

# -------------------------
# Override database dependencies
# -------------------------
async def override_get_db():
    async with TestingSessionLocal() as session:
        yield session

# Create a test session factory
def override_async_session():
    return TestingSessionLocal()

# Override the FastAPI app dependency
app.dependency_overrides[get_db] = override_get_db

@pytest_asyncio.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(
        transport=transport,
        base_url="http://test"
    ) as client:
        yield client


# -------------------------
# Setup / teardown
# -------------------------
@pytest_asyncio.fixture(scope="function", autouse=True)
async def setup_db():
    """Setup database for each test and patch async_session"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # Patch the async_session used by background tasks
    original_async_session = db_session_module.async_session
    db_session_module.async_session = override_async_session

    yield

    # Restore original
    db_session_module.async_session = original_async_session

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

# -------------------------
# Mock AI summary (async)
# -------------------------
async def mock_generate_summary(title, description):
    """Mock that returns immediately"""
    await asyncio.sleep(0.01)  # Small delay to simulate async work
    return f"Mock summary for: {description[:20]}"

# -------------------------
# Helper to create incidents
# -------------------------
async def create_incident(client, title="Test Incident", description="Test Description", severity="high"):
    """Helper function to create an incident via API"""
    resp = await client.post(
        "/incidents/",
        json={
            "title": title,
            "description": description,
            "severity": severity
        }
    )
    return resp


# -------------------------
# Async tests
# -------------------------
@patch("app.main.generate_summary", new_callable=AsyncMock, side_effect=mock_generate_summary)
async def test_create_incident(mock_summary, client):
    resp = await create_incident(client)
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"
    data = resp.json()
    assert data["title"] == "Test Incident"
    assert "id" in data


@patch("app.main.generate_summary", new_callable=AsyncMock, side_effect=mock_generate_summary)
async def test_list_incidents(mock_summary, client):
    # Create multiple incidents
    await create_incident(client, title="List Test 1", description="Check list", severity="low")
    await create_incident(client, title="List Test 2", description="Another test", severity="medium")

    # Wait for background tasks to complete
    await asyncio.sleep(0.3)

    # List all incidents
    resp = await client.get("/incidents/")
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"
    data = resp.json()
    assert isinstance(data, list)
    assert len(data) >= 2
    assert any(inc["title"] == "List Test 1" for inc in data)


@patch("app.main.generate_summary", new_callable=AsyncMock, side_effect=mock_generate_summary)
async def test_get_incident(mock_summary, client):
    resp = await create_incident(client, title="Get Test", description="Check get", severity="medium")
    assert resp.status_code == 200, f"Create failed: {resp.text}"
    incident_id = resp.json()["id"]

    # Wait for background task
    await asyncio.sleep(0.3)

    get_resp = await client.get(f"/incidents/{incident_id}")
    assert get_resp.status_code == 200, f"Expected 200, got {get_resp.status_code}: {get_resp.text}"
    data = get_resp.json()
    assert data["id"] == incident_id
    assert data["title"] == "Get Test"


@patch("app.main.generate_summary", new_callable=AsyncMock, side_effect=mock_generate_summary)
async def test_background_ai_task(mock_summary, client):
    resp = await create_incident(
        client,
        title="Background Task",
        description="Needs AI summary"
    )
    assert resp.status_code == 200, f"Create failed: {resp.text}"
    incident_id = resp.json()["id"]

    # Wait longer for background task to complete
    await asyncio.sleep(0.8)

    # Verify the mock was called
    assert mock_summary.called, "generate_summary was not called"

    # Get the incident and check for AI summary
    get_resp = await client.get(f"/incidents/{incident_id}")
    assert get_resp.status_code == 200, f"Get failed: {get_resp.text}"
    data = get_resp.json()

    print(f"Response data: {data}")  # Debug output

    # Check if ai_summary exists and contains expected content
    assert "ai_summary" in data, f"ai_summary not in response. Available fields: {list(data.keys())}"
    assert data["ai_summary"] is not None, f"ai_summary is None. Full response: {data}"
    assert "Mock summary for: Needs AI summary" in data["ai_summary"], f"Unexpected summary: {data['ai_summary']}"