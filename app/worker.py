# app/worker.py (if you need to keep it)
from app.db.session import async_session
from app.models.incident import Incident
from app.ai.summaries import generate_summary

async def generate_ai_summary(incident_id: int):
    """This function is now redundant since we have update_incident_summary"""
    # Create a new session for this background task
    async with async_session() as session:
        async with session.begin():
            result = await session.get(Incident, incident_id)
            if result:
                summary = await generate_summary(result.title, result.description)
                result.ai_summary = summary