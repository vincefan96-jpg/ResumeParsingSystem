from sqlalchemy import Column, String, TIMESTAMP, ARRAY
from sqlalchemy.sql import func
from app.database import Base

class Skill(Base):
    __tablename__ = "skills"
    
    id = Column(String(100), primary_key=True)
    name = Column(String(100), unique=True, nullable=False)
    category = Column(String(100), nullable=False)
    keywords = Column(ARRAY(String))
    created_at = Column(TIMESTAMP, nullable=False, default=func.now())
