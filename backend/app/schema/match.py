from pydantic import BaseModel, field_validator
from datetime import datetime
from uuid import UUID
from typing import List, Optional, Any
import json


class MatchDetails(BaseModel):
    skill_match: int
    experience_match: int
    education_match: int
    missing_skills: List[str]
    matched_skills: List[str]


class Suggestion(BaseModel):
    type: str
    title: str
    content: str
    priority: str


class MatchRequest(BaseModel):
    resume_id: UUID
    position_id: UUID


class MatchResponse(BaseModel):
    id: UUID
    resume_id: UUID
    position_id: UUID
    score: float
    details: MatchDetails
    suggestions: Optional[List[Suggestion]] = None
    created_at: datetime

    class Config:
        from_attributes = True

    @field_validator('details', mode='before')
    @classmethod
    def parse_details(cls, v: Any) -> Any:
        if isinstance(v, str):
            return json.loads(v)
        return v

    @field_validator('suggestions', mode='before')
    @classmethod
    def parse_suggestions(cls, v: Any) -> Any:
        if isinstance(v, str):
            return json.loads(v)
        return v