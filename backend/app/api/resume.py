from fastapi import APIRouter, Depends, status, UploadFile, File, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.service.resume import ResumeService
from app.service.auth import AuthService
from app.schema.resume import ResumeUploadResponse, ResumeResponse, BatchUploadResponse
from typing import List
from uuid import UUID

router = APIRouter(prefix="/api/resumes", tags=["resumes"])

@router.post("/", response_model=ResumeUploadResponse, status_code=status.HTTP_201_CREATED)
def upload_resume(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user = Depends(AuthService.get_current_user_from_token)
):
    service = ResumeService(db)
    return service.upload_resume(current_user.id, file)

@router.get("/", response_model=List[ResumeResponse])
def list_resumes(
    db: Session = Depends(get_db),
    current_user = Depends(AuthService.get_current_user_from_token)
):
    service = ResumeService(db)
    return service.list_resumes(current_user.id)

@router.get("/search", response_model=List[ResumeResponse])
def search_resumes(
    keyword: str = Query("", description="搜索关键词"),
    db: Session = Depends(get_db),
    current_user = Depends(AuthService.get_current_user_from_token)
):
    service = ResumeService(db)
    return service.search_resumes(current_user.id, keyword)

@router.get("/{resume_id}", response_model=ResumeResponse)
def get_resume(
    resume_id: UUID,
    db: Session = Depends(get_db),
    current_user = Depends(AuthService.get_current_user_from_token)
):
    service = ResumeService(db)
    return service.get_resume(resume_id)

@router.delete("/{resume_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_resume(
    resume_id: UUID,
    db: Session = Depends(get_db),
    current_user = Depends(AuthService.get_current_user_from_token)
):
    service = ResumeService(db)
    service.delete_resume(resume_id)

@router.post("/batch", response_model=BatchUploadResponse, status_code=status.HTTP_201_CREATED)
def upload_resumes(
    files: List[UploadFile] = File(...),
    db: Session = Depends(get_db),
    current_user = Depends(AuthService.get_current_user_from_token)
):
    service = ResumeService(db)
    return service.upload_resumes(current_user.id, files)

@router.get("/today/count")
def get_today_resumes_count(
    db: Session = Depends(get_db),
    current_user = Depends(AuthService.get_current_user_from_token)
):
    service = ResumeService(db)
    count = service.get_today_resumes_count(current_user.id)
    return {"count": count}
