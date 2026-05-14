from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from typing import Dict, Any, List
import numpy as np

class VectorMatcher:
    def __init__(self):
        self.vectorizer = TfidfVectorizer()
    
    def vectorize(self, text: str) -> np.ndarray:
        try:
            return self.vectorizer.fit_transform([text]).toarray()[0]
        except Exception:
            return np.array([])
    
    def fit_transform(self, texts: List[str]) -> np.ndarray:
        return self.vectorizer.fit_transform(texts).toarray()
    
    def calculate_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        if len(vec1) == 0 or len(vec2) == 0:
            return 0.0
        try:
            return cosine_similarity([vec1], [vec2])[0][0]
        except Exception:
            return 0.0
    
    def match(self, resume_data: Dict[str, Any], position_data: Dict[str, Any]) -> Dict[str, Any]:
        from app.ai.skills import SkillExtractor
        skill_extractor = SkillExtractor()
        
        resume_skills = resume_data.get('skills', [])
        position_requirements = position_data.get('requirements', {})
        required_skills = position_requirements.get('skills', [])
        
        matched_skills, missing_skills = skill_extractor.compare_skills(resume_skills, required_skills)
        
        skill_score = int((len(matched_skills) / max(len(required_skills), 1)) * 100)
        
        resume_experience = len(resume_data.get('experience', []))
        position_experience = position_requirements.get('experience', '')
        exp_score = self._calculate_experience_score(resume_experience, position_experience)
        
        resume_education = resume_data.get('education', [])
        position_education = position_requirements.get('education', '')
        edu_score = self._calculate_education_score(resume_education, position_education)
        
        overall_score = int((skill_score * 0.4 + exp_score * 0.3 + edu_score * 0.3))
        
        from app.ai.suggestion import SuggestionGenerator
        suggestion_generator = SuggestionGenerator()
        suggestions = suggestion_generator.generate_suggestions(resume_data, position_data, missing_skills)
        
        return {
            'score': overall_score,
            'details': {
                'skill_match': skill_score,
                'experience_match': exp_score,
                'education_match': edu_score,
                'matched_skills': matched_skills,
                'missing_skills': missing_skills
            },
            'suggestions': suggestions
        }
    
    def _calculate_experience_score(self, resume_exp: int, position_exp: str) -> int:
        if not position_exp:
            return 80
        
        exp_patterns = {
            '1年以下': (0, 1),
            '1-2年': (1, 2),
            '2-3年': (2, 3),
            '3-5年': (3, 5),
            '5-8年': (5, 8),
            '8年以上': (8, float('inf'))
        }
        
        for key, (min_exp, max_exp) in exp_patterns.items():
            if key in position_exp:
                if resume_exp >= min_exp:
                    return min(100, 80 + (resume_exp - min_exp) * 5)
                else:
                    return int((resume_exp / min_exp) * 80)
        
        return 70
    
    def _calculate_education_score(self, resume_edu: List[Dict[str, str]], position_edu: str) -> int:
        if not position_edu:
            return 80
        
        edu_levels = {'大专': 1, '本科': 2, '硕士': 3, '博士': 4}
        resume_level = 0
        
        for edu in resume_edu:
            degree = edu.get('degree', '')
            if degree in edu_levels:
                resume_level = max(resume_level, edu_levels[degree])
        
        position_level = 0
        for level_name, level_value in edu_levels.items():
            if level_name in position_edu:
                position_level = max(position_level, level_value)
        
        if resume_level >= position_level:
            return 100
        elif resume_level == position_level - 1:
            return 70
        else:
            return 40
