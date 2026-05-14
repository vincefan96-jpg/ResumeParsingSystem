from pydantic import BaseModel
from datetime import datetime
from uuid import UUID
from typing import List, Dict

class PositionCreate(BaseModel):
    title: str
    company: str | None = None
    description: str | None = None
    requirements: Dict[str, List[str] | str] | None = None

class PositionResponse(BaseModel):
    id: UUID
    title: str
    company: str | None
    description: str | None
    requirements: Dict[str, List[str] | str] | None
    created_at: datetime
    
    class Config:
        from_attributes = True
