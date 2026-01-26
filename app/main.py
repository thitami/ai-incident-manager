# app/main.py
from fastapi import FastAPI, Depends, BackgroundTasks, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.session import async_session
from app.models.incident import Incident
from app.schemas.incident import IncidentCreate, IncidentRead
from app.ai.summaries import generate_summary

app = FastAPI()

async def get_db() -> AsyncSession:
    async with async_session() as session:
        yield session

# Background task function to update incident with AI summary
async def update_incident_summary(incident_id: int, title: str, description: str):
    """Background task to generate and save AI summary"""
    try:
        # Generate the summary
        summary = await generate_summary(title, description)

        # Import here to allow test mocking
        from app.db.session import async_session as get_session

        # Create a new session for the background task
        async with get_session() as session:
            async with session.begin():
                result = await session.execute(
                    select(Incident).where(Incident.id == incident_id)
                )
                incident = result.scalar_one_or_none()
                if incident:
                    incident.ai_summary = summary
                    # Commit happens automatically at end of session.begin() context
    except Exception as e:
        # Log the error but don't crash the app
        print(f"Error updating incident summary: {e}")
        import traceback
        traceback.print_exc()

@app.post("/incidents/", response_model=IncidentRead)
async def create_incident_endpoint(
    incident: IncidentCreate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    new_incident = Incident(**incident.model_dump())
    db.add(new_incident)
    await db.commit()
    await db.refresh(new_incident)

    incident_id = new_incident.id

    # Schedule background task AFTER commit
    background_tasks.add_task(
        update_incident_summary,
        incident_id,
        new_incident.title,
        new_incident.description
    )
    return new_incident

@app.get("/incidents/", response_model=list[IncidentRead])
async def list_incidents(db: AsyncSession = Depends(get_db)):
    """List all incidents"""
    result = await db.execute(select(Incident))
    incidents = result.scalars().all()
    return incidents

@app.get("/incidents/{incident_id}", response_model=IncidentRead)
async def get_incident(incident_id: int, db: AsyncSession = Depends(get_db)):
    """Get a single incident by ID"""
    result = await db.execute(
        select(Incident).where(Incident.id == incident_id)
    )
    incident = result.scalar_one_or_none()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    return incident