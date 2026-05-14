from sqlalchemy.orm import Session
from app.repository.skill import SkillRepository
from app.utils.redis import redis_client
from typing import List, Dict, Optional
from fastapi import HTTPException

CACHE_EXPIRE_SECONDS = 3600


class SkillService:
    def __init__(self, db: Session):
        self.repository = SkillRepository(db)

    def get_all_skills(self) -> List[Dict]:
        cache_key = "skills:all"
        cached_data = redis_client.get(cache_key)
        if cached_data:
            return cached_data

        skills = self.repository.get_all_skills()
        result = [self._skill_to_dict(skill) for skill in skills]
        redis_client.set(cache_key, result, expire=CACHE_EXPIRE_SECONDS)
        return result

    def get_skills_by_category(self, category: str) -> List[Dict]:
        cache_key = f"skills:category:{category.lower()}"
        cached_data = redis_client.get(cache_key)
        if cached_data:
            return cached_data

        skills = self.repository.get_skills_by_category(category)
        result = [self._skill_to_dict(skill) for skill in skills]
        redis_client.set(cache_key, result, expire=CACHE_EXPIRE_SECONDS)
        return result
    
    def get_skill_by_id(self, skill_id: str) -> Optional[Dict]:
        skill = self.repository.get_skill_by_id(skill_id)
        return self._skill_to_dict(skill) if skill else None
    
    def search_skills(self, keyword: str) -> List[Dict]:
        skills = self.repository.search_skills(keyword)
        return [self._skill_to_dict(skill) for skill in skills]
    
    def create_skill(self, name: str, category: str, keywords: List[str] = None) -> Dict:
        existing = self.repository.get_skill_by_name(name)
        if existing:
            raise HTTPException(status_code=400, detail=f"技能 '{name}' 已存在")

        skill = self.repository.create_skill(name, category, keywords)
        self._invalidate_skills_cache()
        return self._skill_to_dict(skill)

    def batch_create_skills(self, skills_data: List[Dict]) -> Dict:
        created_count = 0
        skipped_count = 0

        for data in skills_data:
            existing = self.repository.get_skill_by_name(data.get('name', ''))
            if existing:
                skipped_count += 1

        skills = self.repository.batch_create_skills(skills_data)
        created_count = len(skills)
        if created_count > 0:
            self._invalidate_skills_cache()

        return {
            'created': created_count,
            'skipped': skipped_count,
            'skills': [self._skill_to_dict(skill) for skill in skills]
        }

    def update_skill(self, skill_id: str, name: str = None, category: str = None, keywords: List[str] = None) -> Optional[Dict]:
        skill = self.repository.update_skill(skill_id, name, category, keywords)
        if skill:
            self._invalidate_skills_cache()
        return self._skill_to_dict(skill) if skill else None

    def delete_skill(self, skill_id: str) -> bool:
        result = self.repository.delete_skill(skill_id)
        if result:
            self._invalidate_skills_cache()
        return result
    
    def get_all_categories(self) -> List[str]:
        return self.repository.get_all_categories()
    
    def count_skills(self) -> int:
        return self.repository.count_skills()
    
    def get_stats(self) -> Dict:
        return {
            'total_skills': self.repository.count_skills(),
            'categories': self.repository.get_all_categories()
        }
    
    def _skill_to_dict(self, skill) -> Dict:
        return {
            'id': skill.id,
            'name': skill.name,
            'category': skill.category,
            'keywords': skill.keywords or [],
            'created_at': skill.created_at.isoformat() if skill.created_at else None
        }

    def _invalidate_skills_cache(self) -> None:
        redis_client.delete_pattern("skills:*")