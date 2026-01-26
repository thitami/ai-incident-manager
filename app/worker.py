from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import async_session
from app.models.incident import Incident
from app.ai.summaries import generate_summary


async def generate_ai_summary(incident_id: int):
    async with async_session() as session:
        result = await session.get(Incident, incident_id)
        if not result:
            return

        summary = await generate_summary(
            title=result.title,
            description=result.description
        )

        result.ai_summary = summary
        await session.commit()
