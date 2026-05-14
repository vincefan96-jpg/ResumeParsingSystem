from sqlalchemy.orm import Session
from app.model.resume import Resume
from uuid import UUID
from typing import List
from datetime import datetime, date

class ResumeRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def get_resume_by_id(self, resume_id: UUID) -> Resume | None:
        return self.db.query(Resume).filter(Resume.id == resume_id).first()
    
    def get_resumes_by_user_id(self, user_id: UUID) -> List[Resume]:
        return self.db.query(Resume).filter(Resume.user_id == user_id).all()
    
    def create_resume(self, user_id: UUID, filename: str, file_path: str) -> Resume:
        resume = Resume(
            user_id=user_id,
            filename=filename,
            file_path=file_path,
            status="pending"
        )
        self.db.add(resume)
        self.db.commit()
        self.db.refresh(resume)
        return resume
    
    def update_resume(self, resume: Resume, **kwargs) -> Resume:
        for key, value in kwargs.items():
            setattr(resume, key, value)
        self.db.commit()
        self.db.refresh(resume)
        return resume
    
    def delete_resume(self, resume: Resume) -> None:
        self.db.delete(resume)
        self.db.commit()
    
    def get_today_resumes_count(self, user_id: UUID) -> int:
        today = date.today()
        start_of_day = datetime.combine(today, datetime.min.time())
        end_of_day = datetime.combine(today, datetime.max.time())
        
        return self.db.query(Resume).filter(
            Resume.user_id == user_id,
            Resume.created_at >= start_of_day,
            Resume.created_at <= end_of_day
        ).count()
    
    def search_resumes(self, user_id: UUID, keyword: str) -> List[Resume]:
        return self.db.query(Resume).filter(
            Resume.user_id == user_id,
            Resume.filename.ilike(f'%{keyword}%')
        ).all()
