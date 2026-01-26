from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.models import Incident

async def create_incident(db: AsyncSession, title: str, description: str, severity: str):
    incident = Incident(title=title, description=description, severity=severity)
    db.add(incident)
    await db.commit()
    await db.refresh(incident)
    return incident

async def get_incidents(db: AsyncSession, skip: int = 0, limit: int = 100):
    result = await db.execute(select(Incident).offset(skip).limit(limit))
    return result.scalars().all()
