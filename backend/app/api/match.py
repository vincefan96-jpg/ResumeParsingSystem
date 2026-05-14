from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.service.match import MatchService
from app.service.auth import AuthService
from app.schema.match import MatchRequest, MatchResponse
from typing import List
from uuid import UUID

router = APIRouter(prefix="/api/match", tags=["match"])

@router.post("/", response_model=MatchResponse)
def match_resume(
    match_request: MatchRequest,
    db: Session = Depends(get_db),
    current_user = Depends(AuthService.get_current_user_from_token)
):
    service = MatchService(db)
    return service.match(match_request.resume_id, match_request.position_id)

@router.get("/{resume_id}/positions", response_model=List[MatchResponse])
def get_match_results(
    resume_id: UUID,
    db: Session = Depends(get_db),
    current_user = Depends(AuthService.get_current_user_from_token)
):
    service = MatchService(db)
    return service.get_match_results(resume_id)

@router.get("/history", response_model=List[MatchResponse])
def get_match_history(
    db: Session = Depends(get_db),
    current_user = Depends(AuthService.get_current_user_from_token)
):
    service = MatchService(db)
    return service.get_all_match_results_for_user(current_user.id)

@router.delete("/{match_id}", status_code=200)
def delete_match_result(
    match_id: UUID,
    db: Session = Depends(get_db),
    current_user = Depends(AuthService.get_current_user_from_token)
):
    service = MatchService(db)
    success = service.delete_match_result(match_id, current_user.id)
    return {"message": "匹配结果删除成功", "success": success}

@router.delete("/resume/{resume_id}/all", status_code=200)
def delete_all_match_results_for_resume(
    resume_id: UUID,
    db: Session = Depends(get_db),
    current_user = Depends(AuthService.get_current_user_from_token)
):
    service = MatchService(db)
    deleted_count = service.delete_match_results_by_resume(resume_id, current_user.id)
    return {"message": f"成功删除 {deleted_count} 条匹配结果", "deleted_count": deleted_count}