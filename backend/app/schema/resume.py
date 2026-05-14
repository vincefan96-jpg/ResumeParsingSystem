from pydantic import BaseModel
from datetime import datetime
from uuid import UUID
from typing import List, Dict, Any

class ResumeCreate(BaseModel):
    name: str | None = None

class ResumeUploadResponse(BaseModel):
    id: UUID
    filename: str
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class ResumeResponse(BaseModel):
    id: UUID
    filename: str
    status: str
    parsed_data: Dict[str, Any] | None
    created_at: datetime
    
    class Config:
        from_attributes = True

class ParsedData(BaseModel):
    name: str | None
    email: str | None
    phone: str | None
    education: List[Dict[str, str]] | None
    skills: List[str] | None
    experience: List[Dict[str, str]] | None

class BatchUploadResult(BaseModel):
    filename: str
    success: bool
    message: str
    resume_id: UUID | None = None

class BatchUploadResponse(BaseModel):
    total_count: int
    success_count: int
    failed_count: int
    results: List[BatchUploadResult]
