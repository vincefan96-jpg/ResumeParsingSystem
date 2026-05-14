import os
import uuid
from sqlalchemy.orm import Session
from app.repository.resume import ResumeRepository
from app.schema.resume import ResumeUploadResponse, ResumeResponse, BatchUploadResponse, BatchUploadResult
from app.ai.parser import NLPParser
from app.config.settings import settings
from fastapi import HTTPException, status, UploadFile
from uuid import UUID
from typing import List

class ResumeService:
    def __init__(self, db: Session):
        self.resume_repo = ResumeRepository(db)
        self.parser = NLPParser()
        os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    
    def upload_resume(self, user_id: UUID, file: UploadFile) -> ResumeUploadResponse:
        allowed_extensions = ['.pdf', '.docx']
        file_extension = os.path.splitext(file.filename)[1].lower()
        
        if file_extension not in allowed_extensions:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="仅支持PDF和Word格式的文件"
            )
        
        file_id = str(uuid.uuid4())
        file_path = os.path.join(settings.UPLOAD_DIR, f"{file_id}{file_extension}")
        
        with open(file_path, "wb") as buffer:
            buffer.write(file.file.read())
        
        resume = self.resume_repo.create_resume(user_id, file.filename, file_path)
        self.parse_resume_async(resume.id)
        
        return ResumeUploadResponse.from_orm(resume)
    
    def parse_resume_async(self, resume_id: UUID):
        resume = self.resume_repo.get_resume_by_id(resume_id)
        if not resume:
            return
        
        try:
            text = self.parser.extract_text(resume.file_path)
            parsed_data = self.parser.parse(text)
            self.resume_repo.update_resume(resume, status="completed", parsed_data=parsed_data)
        except Exception as e:
            self.resume_repo.update_resume(resume, status="failed")
            print(f"Error parsing resume: {e}")
    
    def get_resume(self, resume_id: UUID) -> ResumeResponse:
        resume = self.resume_repo.get_resume_by_id(resume_id)
        if not resume:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="简历不存在"
            )
        return ResumeResponse.from_orm(resume)
    
    def list_resumes(self, user_id: UUID) -> List[ResumeResponse]:
        resumes = self.resume_repo.get_resumes_by_user_id(user_id)
        return [ResumeResponse.from_orm(r) for r in resumes]
    
    def get_today_resumes_count(self, user_id: UUID) -> int:
        return self.resume_repo.get_today_resumes_count(user_id)
    
    def search_resumes(self, user_id: UUID, keyword: str) -> List[ResumeResponse]:
        resumes = self.resume_repo.search_resumes(user_id, keyword)
        return [ResumeResponse.from_orm(r) for r in resumes]
    
    def delete_resume(self, resume_id: UUID) -> None:
        resume = self.resume_repo.get_resume_by_id(resume_id)
        if not resume:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="简历不存在"
            )
        
        from app.repository.match import MatchRepository
        match_repo = MatchRepository(self.resume_repo.db)
        match_repo.delete_by_resume_id(resume_id)
        
        if os.path.exists(resume.file_path):
            os.remove(resume.file_path)
        
        self.resume_repo.delete_resume(resume)
    
    def upload_resumes(self, user_id: UUID, files: List[UploadFile]) -> BatchUploadResponse:
        results: List[BatchUploadResult] = []
        success_count = 0
        failed_count = 0
        allowed_extensions = ['.pdf', '.docx']
        
        for file in files:
            try:
                file_extension = os.path.splitext(file.filename)[1].lower() if file.filename else ''
                
                if not file.filename or file_extension not in allowed_extensions:
                    results.append(BatchUploadResult(
                        filename=file.filename or 'unknown',
                        success=False,
                        message=f"不支持的文件格式: {file_extension}"
                    ))
                    failed_count += 1
                    continue
                
                file_id = str(uuid.uuid4())
                file_path = os.path.join(settings.UPLOAD_DIR, f"{file_id}{file_extension}")
                
                with open(file_path, "wb") as buffer:
                    buffer.write(file.file.read())
                
                resume = self.resume_repo.create_resume(user_id, file.filename, file_path)
                self.parse_resume_async(resume.id)
                
                results.append(BatchUploadResult(
                    filename=file.filename,
                    success=True,
                    message="上传成功，正在解析",
                    resume_id=resume.id
                ))
                success_count += 1
            except Exception as e:
                results.append(BatchUploadResult(
                    filename=file.filename or 'unknown',
                    success=False,
                    message=f"上传失败: {str(e)}"
                ))
                failed_count += 1
        
        return BatchUploadResponse(
            total_count=len(files),
            success_count=success_count,
            failed_count=failed_count,
            results=results
        )
