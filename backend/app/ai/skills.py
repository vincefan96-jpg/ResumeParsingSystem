import re
from typing import List, Set, Dict, Optional, Tuple
from sqlalchemy.orm import Session

SKILL_SYNONYMS = {
    'javascript': ['js', 'javascript', 'ecmascript'],
    'typescript': ['ts', 'typescript'],
    'react': ['reactjs', 'react.js', 'react'],
    'vue': ['vuejs', 'vue.js', 'vue'],
    'angular': ['angularjs', 'angular'],
    'python': ['py', 'python3', 'python'],
    'java': ['java', 'jdk', 'jre'],
    'cpp': ['cpp', 'c++', 'cplusplus'],
    'csharp': ['c#', 'csharp'],
    'go': ['go', 'golang'],
    'rust': ['rust', 'rustlang'],
    'ruby': ['ruby', 'rails'],
    'php': ['php', 'php7', 'php8'],
    'swift': ['swift', 'swiftui'],
    'kotlin': ['kotlin', 'kotlin-multiplatform'],
    'dart': ['dart', 'flutter'],
    'scala': ['scala', 'scalajs'],
    'groovy': ['groovy', 'grails'],
    'perl': ['perl', 'perl5'],
    'shell': ['shell', 'bash', 'sh'],
    'django': ['django', 'django-rest', 'drf'],
    'flask': ['flask', 'flask-restful'],
    'fastapi': ['fastapi', 'fast-api'],
    'express': ['express', 'expressjs'],
    'nestjs': ['nestjs', 'nest'],
    'spring': ['spring', 'springboot', 'spring-boot'],
    'rails': ['rails', 'ruby-on-rails'],
    'laravel': ['laravel', 'laravel-framework'],
    'postgresql': ['postgres', 'postgresql', 'psql'],
    'mysql': ['mysql', 'mysqldb', 'mariadb'],
    'mongodb': ['mongo', 'mongodb', 'mongod'],
    'redis': ['redis', 'redisdb', 'redisserver'],
    'sqlite': ['sqlite', 'sqlite3'],
    'oracle': ['oracle', 'oracledb'],
    'sqlserver': ['sqlserver', 'mssql', 'sql-server'],
    'cassandra': ['cassandra', 'datastax'],
    'elasticsearch': ['elasticsearch', 'es'],
    'dynamodb': ['dynamodb', 'aws-dynamo'],
    'docker': ['docker', 'docker-compose', 'dockercompose'],
    'kubernetes': ['k8s', 'kubernetes', 'kube'],
    'aws': ['amazon web services', 'aws', 'amazonaws'],
    'azure': ['microsoft azure', 'azure', 'msazure'],
    'gcp': ['google cloud platform', 'gcp', 'google cloud'],
    'terraform': ['terraform', 'tf'],
    'jenkins': ['jenkins', 'jenkins-ci'],
    'gitlab-ci': ['gitlab-ci', 'gitlabci', 'gitlab'],
    'github-actions': ['github-actions', 'gh-actions', 'actions'],
    'prometheus': ['prometheus', 'prom'],
    'grafana': ['grafana', 'graf'],
    'pytorch': ['pytorch', 'torch'],
    'tensorflow': ['tensorflow', 'tf'],
    'scikit-learn': ['scikit-learn', 'sklearn', 'scikitlearn'],
    'numpy': ['numpy', 'np'],
    'pandas': ['pandas', 'pd'],
    'spacy': ['spacy', 'spa-cy'],
    'nltk': ['nltk', 'natural-language-toolkit'],
    'transformers': ['transformers', 'huggingface', 'hf'],
    'opencv': ['opencv', 'cv2'],
    'xgboost': ['xgboost', 'xgb'],
    'lightgbm': ['lightgbm', 'lgbm'],
    'react-native': ['react-native', 'rn', 'reactnative'],
    'flutter': ['flutter', 'dart-flutter'],
    'ios': ['ios', 'swift-ios', 'apple-ios'],
    'android': ['android', 'android-studio', 'androiddev'],
    'xcode': ['xcode', 'apple-xcode'],
    'android-studio': ['android-studio', 'androidstudio'],
    'pytest': ['pytest', 'py-test'],
    'jest': ['jest', 'jestjs'],
    'cypress': ['cypress', 'cypress-io'],
    'selenium': ['selenium', 'selenium-webdriver'],
    'playwright': ['playwright', 'ms-playwright'],
    'unittest': ['unittest', 'python-unittest'],
    'mock': ['mock', 'unittest-mock'],
    'sass': ['sass', 'scss'],
    'less': ['less', 'lesscss'],
    'webpack': ['webpack', 'wp'],
    'vite': ['vite', 'vitejs'],
    'html': ['html', 'html5'],
    'css': ['css', 'css3', 'stylesheet'],
    'tailwindcss': ['tailwindcss', 'tailwind', 'tw'],
    'svelte': ['svelte', 'sveltekit'],
    'nextjs': ['nextjs', 'next', 'next-js'],
    'nuxt': ['nuxt', 'nuxtjs', 'nuxt-js'],
}

CONTEXT_KEYWORDS = {
    'programming': ['开发', '编程', '语言', '语言栈', '编程语言', 'code', 'coding', 'programming'],
    'web_frontend': ['前端', 'web', 'ui', '界面', '框架', 'frontend', 'webdev', 'interface'],
    'web_backend': ['后端', '服务端', 'api', '接口', 'backend', 'server', 'service'],
    'database': ['数据库', 'db', '存储', '数据', 'database', 'sql', 'nosql'],
    'devops': ['部署', '运维', 'ci/cd', '容器', 'devops', 'docker', 'kubernetes'],
    'ai_ml': ['机器学习', '深度学习', 'ai', '人工智能', '算法', 'ml', 'deep-learning'],
    'mobile': ['移动', '手机', 'app', '移动端', 'mobile', 'ios', 'android'],
    'testing': ['测试', '自动化', '单元测试', '测试框架', 'testing', 'automation'],
}

class SkillExtractor:
    def __init__(self, db: Session = None):
        self.db = db
        self.skills_set = set()
        self.skill_categories = {}
        self.synonym_map = {}
        self.keyword_skill_map = {}
        self._init_skills()
    
    def _init_skills(self):
        if self.db:
            self._load_from_database()
        else:
            self._load_default_skills()
        self._build_synonym_map()
    
    def _load_from_database(self):
        from app.repository.skill import SkillRepository
        repo = SkillRepository(self.db)
        skills = repo.get_all_skills()
        
        for skill in skills:
            name = skill.name.lower()
            category = skill.category.lower()
            
            if category not in self.skill_categories:
                self.skill_categories[category] = []
            self.skill_categories[category].append(name)
            self.skills_set.add(name)
            
            if skill.keywords:
                for keyword in skill.keywords:
                    self.keyword_skill_map[keyword.lower()] = name
    
    def _load_default_skills(self):
        default_categories = {
            'programming': ['python', 'java', 'javascript', 'typescript', 'go', 'rust', 'cpp', 'c', 'ruby', 'php', 'swift', 'kotlin', 'dart', 'scala', 'groovy', 'perl', 'shell', 'bash'],
            'web_frontend': ['react', 'vue', 'angular', 'svelte', 'nextjs', 'nuxt', 'tailwindcss', 'sass', 'less', 'webpack', 'vite', 'html', 'css'],
            'web_backend': ['django', 'flask', 'fastapi', 'express', 'nestjs', 'spring', 'springboot', 'rails', 'laravel', 'django-rest-framework'],
            'database': ['postgresql', 'mysql', 'mongodb', 'redis', 'sqlite', 'oracle', 'sqlserver', 'cassandra', 'elasticsearch', 'dynamodb'],
            'devops': ['docker', 'kubernetes', 'aws', 'azure', 'gcp', 'terraform', 'jenkins', 'gitlab-ci', 'github-actions', 'prometheus', 'grafana'],
            'ai_ml': ['pytorch', 'tensorflow', 'scikit-learn', 'numpy', 'pandas', 'spacy', 'nltk', 'transformers', 'opencv', 'xgboost', 'lightgbm'],
            'mobile': ['react-native', 'flutter', 'ios', 'android', 'xcode', 'android-studio'],
            'testing': ['pytest', 'jest', 'cypress', 'selenium', 'playwright', 'unittest', 'mock']
        }
        
        self.skill_categories = default_categories
        self.skills_set = set(skill for category in default_categories.values() for skill in category)
    
    def _build_synonym_map(self):
        for standard_name, synonyms in SKILL_SYNONYMS.items():
            for synonym in synonyms:
                self.synonym_map[synonym.lower()] = standard_name.lower()
    
    def extract_skills(self, text: str, min_confidence: float = 0.2) -> List[str]:
        text_lower = text.lower()
        found_skills = set()
        
        for skill in self.skills_set:
            confidence = self._calculate_confidence(skill, text_lower)
            if confidence >= min_confidence:
                found_skills.add(skill)
        
        return sorted(list(found_skills))
    
    def extract_skills_with_confidence(self, text: str) -> List[Tuple[str, float]]:
        text_lower = text.lower()
        results = []
        
        for skill in self.skills_set:
            confidence = self._calculate_confidence(skill, text_lower)
            if confidence > 0:
                results.append((skill, confidence))
        
        results.sort(key=lambda x: x[1], reverse=True)
        return results
    
    def _calculate_confidence(self, skill: str, text: str) -> float:
        score = 0.0
        
        if skill in self.synonym_map.values():
            for synonym, standard_name in self.synonym_map.items():
                if standard_name == skill:
                    if re.search(rf'(?:\b|[^\w]){re.escape(synonym)}(?:\b|[^\w])', text):
                        score += 0.5
        
        if re.search(rf'(?:\b|[^\w]){re.escape(skill)}(?:\b|[^\w])', text):
            score += 0.6
        
        if skill in self.keyword_skill_map:
            keywords = [k for k, v in self.keyword_skill_map.items() if v == skill]
            for keyword in keywords:
                if keyword in text:
                    score += 0.1
        
        category = self.get_skill_category(skill)
        if category and category in CONTEXT_KEYWORDS:
            for keyword in CONTEXT_KEYWORDS[category]:
                if keyword.lower() in text:
                    score += 0.05
        
        count = len(re.findall(rf'(?:\b|[^\w]){re.escape(skill)}(?:\b|[^\w])', text))
        if count > 1:
            score += min(0.2, (count - 1) * 0.05)
        
        return min(score, 1.0)
    
    def get_skill_category(self, skill: str) -> Optional[str]:
        skill_lower = skill.lower()
        for category, skills in self.skill_categories.items():
            if skill_lower in skills:
                return category
        return None
    
    def compare_skills(self, resume_skills: List[str], required_skills: List[str]) -> Tuple[List[str], List[str]]:
        resume_skills_lower = set(s.lower() for s in resume_skills)
        required_skills_lower = set(s.lower() for s in required_skills)
        
        matched = []
        missing = []
        
        for skill in required_skills:
            skill_lower = skill.lower()
            if skill_lower in resume_skills_lower:
                matched.append(skill)
            elif skill_lower in self.synonym_map:
                standard_name = self.synonym_map[skill_lower]
                if standard_name in resume_skills_lower:
                    matched.append(skill)
            else:
                missing.append(skill)
        
        return matched, missing