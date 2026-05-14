from sqlalchemy.orm import Session
from app.model.match_result import MatchResult
from uuid import UUID
from typing import List

class MatchRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def get_match_result_by_id(self, match_id: UUID) -> MatchResult | None:
        return self.db.query(MatchResult).filter(MatchResult.id == match_id).first()
    
    def get_match_results_by_resume_id(self, resume_id: UUID) -> List[MatchResult]:
        return self.db.query(MatchResult).filter(MatchResult.resume_id == resume_id).all()
    
    def get_match_results_by_position_id(self, position_id: UUID) -> List[MatchResult]:
        return self.db.query(MatchResult).filter(MatchResult.position_id == position_id).all()
    
    def create_match_result(self, resume_id: UUID, position_id: UUID, score: float, details: dict, suggestions: list = None) -> MatchResult:
        match_result = MatchResult(
            resume_id=resume_id,
            position_id=position_id,
            score=score,
            details=details,
            suggestions=suggestions
        )
        self.db.add(match_result)
        self.db.commit()
        self.db.refresh(match_result)
        return match_result
    
    def get_all_match_results(self, user_id: UUID) -> List[MatchResult]:
        from app.model.resume import Resume
        return self.db.query(MatchResult).\
            join(Resume, MatchResult.resume_id == Resume.id).\
            filter(Resume.user_id == user_id).\
            order_by(MatchResult.created_at.desc()).\
            all()
    
    def delete_match_result(self, match_result: MatchResult) -> None:
        self.db.delete(match_result)
        self.db.commit()
    
    def delete_by_resume_id(self, resume_id: UUID) -> None:
        self.db.query(MatchResult).filter(MatchResult.resume_id == resume_id).delete()
        self.db.commit()
