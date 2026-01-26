# app/schemas/incident.py
from pydantic import BaseModel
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

    class Config:
        orm_mode = True
