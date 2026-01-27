# app/schemas/incident.py
from pydantic import BaseModel
from pydantic import ConfigDict
from typing import Optional
from datetime import datetime

class IncidentCreate(BaseModel):
    title: str
    description: Optional[str] = None
    severity: str

class IncidentRead(BaseModel):
    id: int
    title: str
    description: Optional[str]
    severity: str
    ai_summary: Optional[str]
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True  # replaces orm_mode in Pydantic v2
    )
