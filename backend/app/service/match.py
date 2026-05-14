from sqlalchemy.orm import Session
from app.repository.match import MatchRepository
from app.repository.resume import ResumeRepository
from app.repository.position import PositionRepository
from app.schema.match import MatchRequest, MatchResponse
from app.ai.matcher import VectorMatcher
from app.utils.redis import redis_client
from fastapi import HTTPException, status
from uuid import UUID
from typing import List

MATCH_CACHE_EXPIRE_SECONDS = 1800


class MatchService:
    def __init__(self, db: Session):
        self.match_repo = MatchRepository(db)
        self.resume_repo = ResumeRepository(db)
        self.position_repo = PositionRepository(db)
        self.matcher = VectorMatcher()

    def match(self, resume_id: UUID, position_id: UUID) -> MatchResponse:
        cache_key = f"match:{resume_id}:{position_id}"
        cached_result = redis_client.get(cache_key)
        if cached_result:
            return MatchResponse(**cached_result)

        resume = self.resume_repo.get_resume_by_id(resume_id)
        if not resume:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="简历不存在"
            )

        position = self.position_repo.get_position_by_id(position_id)
        if not position:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="职位不存在"
            )

        if resume.status != "completed":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="简历尚未解析完成"
            )

        resume_data = resume.parsed_data or {}
        position_data = {
            'title': position.title,
            'description': position.description,
            'requirements': position.requirements or {}
        }

        result = self.matcher.match(resume_data, position_data)

        match_result = self.match_repo.create_match_result(
            resume_id=resume_id,
            position_id=position_id,
            score=result['score'],
            details=result['details'],
            suggestions=result.get('suggestions')
        )

        response = MatchResponse.from_orm(match_result)
        response.suggestions = result.get('suggestions', [])

        redis_client.set(cache_key, response.model_dump(mode='json'), expire=MATCH_CACHE_EXPIRE_SECONDS)

        return response
    
    def batch_match(self, resume_id: UUID, position_ids: List[UUID]) -> List[MatchResponse]:
        results = []
        for position_id in position_ids:
            try:
                result = self.match(resume_id, position_id)
                results.append(result)
            except Exception:
                continue
        return results
    
    def get_match_results(self, resume_id: UUID) -> List[MatchResponse]:
        match_results = self.match_repo.get_match_results_by_resume_id(resume_id)
        return [MatchResponse.from_orm(mr) for mr in match_results]
    
    def get_all_match_results_for_user(self, user_id: UUID) -> List[MatchResponse]:
        match_results = self.match_repo.get_all_match_results(user_id)
        return [MatchResponse.from_orm(mr) for mr in match_results]
    
    def delete_match_result(self, match_id: UUID, user_id: UUID) -> bool:
        match_result = self.match_repo.get_match_result_by_id(match_id)
        if not match_result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="匹配结果不存在"
            )

        resume = self.resume_repo.get_resume_by_id(match_result.resume_id)
        if not resume or resume.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无权删除此匹配结果"
            )

        cache_key = f"match:{match_result.resume_id}:{match_result.position_id}"
        redis_client.delete(cache_key)

        self.match_repo.delete_match_result(match_result)
        return True

    def delete_match_results_by_resume(self, resume_id: UUID, user_id: UUID) -> int:
        resume = self.resume_repo.get_resume_by_id(resume_id)
        if not resume or resume.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无权删除此匹配结果"
            )

        existing_results = self.match_repo.get_match_results_by_resume_id(resume_id)
        count = len(existing_results)

        redis_client.delete_pattern(f"match:{resume_id}:*")

        self.match_repo.delete_by_resume_id(resume_id)
        return count