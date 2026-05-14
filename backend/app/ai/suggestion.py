from typing import Dict, Any, List

class SuggestionGenerator:
    def __init__(self):
        self.skill_categories = {
            'programming': ['Python', 'Java', 'JavaScript', 'TypeScript', 'Go', 'Rust', 'C++', 'C#'],
            'framework': ['React', 'Vue', 'Angular', 'Django', 'Flask', 'Spring', 'FastAPI'],
            'database': ['MySQL', 'PostgreSQL', 'MongoDB', 'Redis', 'SQLite'],
            'cloud': ['AWS', 'Azure', 'GCP', 'Docker', 'Kubernetes'],
            'tools': ['Git', 'Docker', 'Jenkins', 'CI/CD', 'Jira'],
        }
    
    def generate_suggestions(self, resume_data: Dict[str, Any], position_data: Dict[str, Any], missing_skills: List[str] = None) -> List[Dict[str, str]]:
        suggestions = []
        
        position_requirements = position_data.get('requirements', {})
        
        if missing_skills is None:
            resume_skills = resume_data.get('skills', [])
            required_skills = position_requirements.get('skills', [])
            missing_skills = [skill for skill in required_skills if skill not in resume_skills]
        
        if missing_skills:
            suggestions.append({
                'type': 'skill',
                'title': '技能提升建议',
                'content': f'您的简历中缺少以下关键技能：{", ".join(missing_skills)}。建议通过在线课程或项目实践来提升这些技能。',
                'priority': 'high'
            })
        
        resume_exp = len(resume_data.get('experience', []))
        exp_requirement = position_requirements.get('experience', '')
        if exp_requirement and resume_exp < self._parse_experience(exp_requirement):
            suggestions.append({
                'type': 'experience',
                'title': '经验补充建议',
                'content': f'职位要求{exp_requirement}经验，建议突出相关项目经验，量化工作成果。',
                'priority': 'medium'
            })
        
        resume_edu = resume_data.get('education', [])
        edu_requirement = position_requirements.get('education', '')
        if edu_requirement and not self._check_education(resume_edu, edu_requirement):
            suggestions.append({
                'type': 'education',
                'title': '学历匹配建议',
                'content': f'职位要求{edu_requirement}学历，建议在简历中突出相关专业背景和学术成果。',
                'priority': 'low'
            })
        
        if not resume_data.get('name'):
            suggestions.append({
                'type': 'info',
                'title': '基本信息完善',
                'content': '建议在简历中添加姓名信息，方便HR联系您。',
                'priority': 'medium'
            })
        
        if not resume_data.get('email'):
            suggestions.append({
                'type': 'info',
                'title': '联系方式完善',
                'content': '建议添加邮箱地址，这是HR联系您的主要方式。',
                'priority': 'high'
            })
        
        if not resume_data.get('phone'):
            suggestions.append({
                'type': 'info',
                'title': '联系方式完善',
                'content': '建议添加手机号码，方便HR快速联系您。',
                'priority': 'medium'
            })
        
        return suggestions
    
    def _parse_experience(self, exp_str: str) -> int:
        exp_patterns = {
            '1年以下': 1,
            '1-2年': 2,
            '2-3年': 3,
            '3-5年': 5,
            '5-8年': 8,
            '8年以上': 10
        }
        for key, value in exp_patterns.items():
            if key in exp_str:
                return value
        return 0
    
    def _check_education(self, resume_edu: List[Dict[str, str]], requirement: str) -> bool:
        edu_levels = {'大专': 1, '本科': 2, '硕士': 3, '博士': 4}
        resume_level = 0
        
        for edu in resume_edu:
            degree = edu.get('degree', '')
            if degree in edu_levels:
                resume_level = max(resume_level, edu_levels[degree])
        
        for level_name, level_value in edu_levels.items():
            if level_name in requirement:
                return resume_level >= level_value
        
        return True
