from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.service.skill import SkillService
from typing import List, Dict

router = APIRouter(prefix="/skills", tags=["skills"])

@router.get("/", response_model=List[Dict])
def get_all_skills(db: Session = Depends(get_db)):
    service = SkillService(db)
    return service.get_all_skills()

@router.get("/categories", response_model=List[str])
def get_all_categories(db: Session = Depends(get_db)):
    service = SkillService(db)
    return service.get_all_categories()

@router.get("/category/{category}", response_model=List[Dict])
def get_skills_by_category(category: str, db: Session = Depends(get_db)):
    service = SkillService(db)
    return service.get_skills_by_category(category)

@router.get("/search", response_model=List[Dict])
def search_skills(keyword: str, db: Session = Depends(get_db)):
    service = SkillService(db)
    return service.search_skills(keyword)

@router.get("/{skill_id}", response_model=Dict)
def get_skill_by_id(skill_id: str, db: Session = Depends(get_db)):
    service = SkillService(db)
    skill = service.get_skill_by_id(skill_id)
    if not skill:
        raise HTTPException(status_code=404, detail="技能不存在")
    return skill

@router.post("/", response_model=Dict, status_code=201)
def create_skill(
    name: str,
    category: str,
    keywords: List[str] = None,
    db: Session = Depends(get_db)
):
    service = SkillService(db)
    return service.create_skill(name, category, keywords)

@router.post("/batch", response_model=Dict)
def batch_create_skills(
    skills: List[Dict],
    db: Session = Depends(get_db)
):
    service = SkillService(db)
    return service.batch_create_skills(skills)

@router.put("/{skill_id}", response_model=Dict)
def update_skill(
    skill_id: str,
    name: str = None,
    category: str = None,
    keywords: List[str] = None,
    db: Session = Depends(get_db)
):
    service = SkillService(db)
    skill = service.update_skill(skill_id, name, category, keywords)
    if not skill:
        raise HTTPException(status_code=404, detail="技能不存在")
    return skill

@router.delete("/{skill_id}", response_model=Dict)
def delete_skill(skill_id: str, db: Session = Depends(get_db)):
    service = SkillService(db)
    success = service.delete_skill(skill_id)
    if not success:
        raise HTTPException(status_code=404, detail="技能不存在")
    return {"message": "技能删除成功"}

@router.get("/stats", response_model=Dict)
def get_skill_stats(db: Session = Depends(get_db)):
    service = SkillService(db)
    return service.get_stats()