import pytest
from unittest.mock import patch, AsyncMock
from httpx import AsyncClient

# Helper to create incident
async def create_incident(client: AsyncClient, title: str, description: str, severity: str = "medium"):
    payload = {"title": title, "description": description, "severity": severity}
    resp = await client.post("/incidents/", json=payload)
    return resp

# -----------------------------
# Tests
# -----------------------------
@pytest.mark.asyncio
async def test_create_incident(client: AsyncClient):
    resp = await create_incident(client, "Test Incident", "Check creation")
    assert resp.status_code == 200
    data = resp.json()
    assert data["title"] == "Test Incident"
    assert data["ai_summary"] is None

@pytest.mark.asyncio
async def test_list_incidents(client: AsyncClient):
    await create_incident(client, "Incident 1", "Listing test")
    await create_incident(client, "Incident 2", "Listing test 2")
    resp = await client.get("/incidents/")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 2
    assert data[0]["title"] == "Incident 1"

@pytest.mark.asyncio
async def test_get_incident(client: AsyncClient):
    resp = await create_incident(client, "Get Test", "Check get")
    incident_id = resp.json()["id"]
    resp = await client.get(f"/incidents/{incident_id}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["title"] == "Get Test"

@pytest.mark.asyncio
@patch("app.main.generate_summary", new_callable=AsyncMock)
async def test_background_ai_task(mock_summary, client: AsyncClient):
    mock_summary.return_value = "AI Summary Mocked"
    resp = await create_incident(client, "Background Task", "Needs AI summary")
    incident_id = resp.json()["id"]
    resp = await client.post(f"/incidents/{incident_id}/summarize")
    assert resp.status_code == 200
    assert resp.json()["message"] == "AI summary started in background"
