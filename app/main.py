# app/main.py
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from datetime import datetime
from app.models.incident import Incident
from app.schemas.incident import IncidentCreate, IncidentRead
from app.db.session import get_db, AsyncSessionLocal
from app.ai import generate_summary
import asyncio


app = FastAPI(title="AI Incident Manager")

# -----------------------------
# CRUD Routes
# -----------------------------

@app.post("/incidents/", response_model=IncidentRead)
async def create_incident(
    incident: IncidentCreate,
    session: AsyncSession = Depends(get_db)
):
    new_incident = Incident(
        title=incident.title,
        description=incident.description,
        severity=incident.severity,
        created_at=datetime.utcnow(),
        ai_summary=None
    )
    session.add(new_incident)
    await session.commit()
    await session.refresh(new_incident)
    return new_incident

@app.get("/incidents/", response_model=list[IncidentRead])
async def list_incidents(session: AsyncSession = Depends(get_db)):
    result = await session.execute(select(Incident))
    incidents = result.scalars().all()
    return incidents

@app.get("/incidents/{incident_id}", response_model=IncidentRead)
async def get_incident(incident_id: int, session: AsyncSession = Depends(get_db)):
    result = await session.execute(select(Incident).where(Incident.id == incident_id))
    incident = result.scalars().first()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    return incident

@app.post("/incidents/{incident_id}/summarize")
async def summarize_incident(incident_id: int, session: AsyncSession = Depends(get_db)):
    result = await session.execute(select(Incident).where(Incident.id == incident_id))
    incident = result.scalars().first()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    async def run_summary():
        async with AsyncSessionLocal() as bg_session:  # <-- NEW session
            incident_in_bg = await bg_session.get(Incident, incident_id)
            incident_in_bg.ai_summary = await generate_summary(incident.description)
            bg_session.add(incident_in_bg)
            await bg_session.commit()

    asyncio.create_task(run_summary())
    return {"message": "AI summary started in background"}

