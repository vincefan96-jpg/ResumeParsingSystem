from sqlalchemy.orm import Session
from app.model.skill import Skill
from typing import List, Optional
import uuid

class SkillRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def get_all_skills(self) -> List[Skill]:
        return self.db.query(Skill).all()
    
    def get_skills_by_category(self, category: str) -> List[Skill]:
        return self.db.query(Skill).filter(Skill.category == category).all()
    
    def get_skill_by_id(self, skill_id: str) -> Optional[Skill]:
        return self.db.query(Skill).filter(Skill.id == skill_id).first()
    
    def get_skill_by_name(self, name: str) -> Optional[Skill]:
        return self.db.query(Skill).filter(Skill.name.ilike(f"%{name}%")).first()
    
    def search_skills(self, keyword: str) -> List[Skill]:
        return self.db.query(Skill).filter(
            Skill.name.ilike(f"%{keyword}%") | 
            Skill.category.ilike(f"%{keyword}%")
        ).all()
    
    def create_skill(self, name: str, category: str, keywords: List[str] = None) -> Skill:
        skill = Skill(
            id=str(uuid.uuid4()),
            name=name.lower(),
            category=category.lower(),
            keywords=keywords or []
        )
        self.db.add(skill)
        self.db.commit()
        self.db.refresh(skill)
        return skill
    
    def batch_create_skills(self, skills_data: List[dict]) -> List[Skill]:
        created_skills = []
        for data in skills_data:
            existing = self.db.query(Skill).filter(Skill.name == data['name'].lower()).first()
            if not existing:
                skill = Skill(
                    id=str(uuid.uuid4()),
                    name=data['name'].lower(),
                    category=data['category'].lower(),
                    keywords=data.get('keywords', [])
                )
                self.db.add(skill)
                created_skills.append(skill)
        self.db.commit()
        for skill in created_skills:
            self.db.refresh(skill)
        return created_skills
    
    def update_skill(self, skill_id: str, name: str = None, category: str = None, keywords: List[str] = None) -> Optional[Skill]:
        skill = self.get_skill_by_id(skill_id)
        if skill:
            if name:
                skill.name = name.lower()
            if category:
                skill.category = category.lower()
            if keywords is not None:
                skill.keywords = keywords
            self.db.commit()
            self.db.refresh(skill)
        return skill
    
    def delete_skill(self, skill_id: str) -> bool:
        skill = self.get_skill_by_id(skill_id)
        if skill:
            self.db.delete(skill)
            self.db.commit()
            return True
        return False
    
    def delete_skill_by_name(self, name: str) -> bool:
        skill = self.db.query(Skill).filter(Skill.name == name.lower()).first()
        if skill:
            self.db.delete(skill)
            self.db.commit()
            return True
        return False
    
    def get_all_categories(self) -> List[str]:
        result = self.db.query(Skill.category).distinct().all()
        return [row[0] for row in result]
    
    def count_skills(self) -> int:
        return self.db.query(Skill).count()
    
    def count_by_category(self) -> dict:
        result = self.db.query(Skill.category, Skill.category).group_by(Skill.category).all()
        return {row[0]: row[1] for row in result}