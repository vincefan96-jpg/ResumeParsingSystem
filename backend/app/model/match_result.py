import uuid
from sqlalchemy import Column, DECIMAL, TIMESTAMP, ForeignKey, func
from sqlalchemy.dialects.postgresql import UUID, JSONB
from app.database import Base

class MatchResult(Base):
    __tablename__ = "match_results"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    resume_id = Column(UUID(as_uuid=True), ForeignKey("resumes.id"), nullable=False)
    position_id = Column(UUID(as_uuid=True), ForeignKey("positions.id"), nullable=False)
    score = Column(DECIMAL(5, 2), nullable=False)
    details = Column(JSONB)
    suggestions = Column(JSONB)
    created_at = Column(TIMESTAMP, nullable=False, default=func.now())
