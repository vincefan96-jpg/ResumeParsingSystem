import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import engine, get_db, Base
from app.model.skill import Skill

INITIAL_SKILLS = [
    {'name': 'python', 'category': 'programming', 'keywords': ['py', 'python3']},
    {'name': 'java', 'category': 'programming', 'keywords': ['jdk', 'jre']},
    {'name': 'javascript', 'category': 'programming', 'keywords': ['js', 'ecmascript']},
    {'name': 'typescript', 'category': 'programming', 'keywords': ['ts']},
    {'name': 'go', 'category': 'programming', 'keywords': ['golang']},
    {'name': 'rust', 'category': 'programming', 'keywords': ['rustlang']},
    {'name': 'cpp', 'category': 'programming', 'keywords': ['c++', 'cplusplus']},
    {'name': 'c', 'category': 'programming', 'keywords': []},
    {'name': 'ruby', 'category': 'programming', 'keywords': ['rails']},
    {'name': 'php', 'category': 'programming', 'keywords': ['php7', 'php8']},
    {'name': 'swift', 'category': 'programming', 'keywords': ['swiftui']},
    {'name': 'kotlin', 'category': 'programming', 'keywords': ['kotlin-multiplatform']},
    {'name': 'dart', 'category': 'programming', 'keywords': ['flutter']},
    {'name': 'scala', 'category': 'programming', 'keywords': ['scalajs']},
    {'name': 'groovy', 'category': 'programming', 'keywords': ['grails']},
    {'name': 'perl', 'category': 'programming', 'keywords': ['perl5']},
    {'name': 'shell', 'category': 'programming', 'keywords': ['bash', 'sh']},
    {'name': 'bash', 'category': 'programming', 'keywords': ['shell']},
    {'name': 'react', 'category': 'web_frontend', 'keywords': ['reactjs', 'react.js']},
    {'name': 'vue', 'category': 'web_frontend', 'keywords': ['vuejs', 'vue.js']},
    {'name': 'angular', 'category': 'web_frontend', 'keywords': ['angularjs']},
    {'name': 'svelte', 'category': 'web_frontend', 'keywords': ['sveltekit']},
    {'name': 'nextjs', 'category': 'web_frontend', 'keywords': ['next', 'next-js']},
    {'name': 'nuxt', 'category': 'web_frontend', 'keywords': ['nuxtjs', 'nuxt-js']},
    {'name': 'tailwindcss', 'category': 'web_frontend', 'keywords': ['tailwind', 'tw']},
    {'name': 'sass', 'category': 'web_frontend', 'keywords': ['scss']},
    {'name': 'less', 'category': 'web_frontend', 'keywords': ['lesscss']},
    {'name': 'webpack', 'category': 'web_frontend', 'keywords': ['wp']},
    {'name': 'vite', 'category': 'web_frontend', 'keywords': ['vitejs']},
    {'name': 'html', 'category': 'web_frontend', 'keywords': ['html5']},
    {'name': 'css', 'category': 'web_frontend', 'keywords': ['css3', 'stylesheet']},
    {'name': 'django', 'category': 'web_backend', 'keywords': ['django-rest', 'drf']},
    {'name': 'flask', 'category': 'web_backend', 'keywords': ['flask-restful']},
    {'name': 'fastapi', 'category': 'web_backend', 'keywords': ['fast-api']},
    {'name': 'express', 'category': 'web_backend', 'keywords': ['expressjs']},
    {'name': 'nestjs', 'category': 'web_backend', 'keywords': ['nest']},
    {'name': 'spring', 'category': 'web_backend', 'keywords': ['springboot', 'spring-boot']},
    {'name': 'springboot', 'category': 'web_backend', 'keywords': ['spring']},
    {'name': 'rails', 'category': 'web_backend', 'keywords': ['ruby-on-rails']},
    {'name': 'laravel', 'category': 'web_backend', 'keywords': ['laravel-framework']},
    {'name': 'django-rest-framework', 'category': 'web_backend', 'keywords': ['drf']},
    {'name': 'postgresql', 'category': 'database', 'keywords': ['postgres', 'psql']},
    {'name': 'mysql', 'category': 'database', 'keywords': ['mysqldb', 'mariadb']},
    {'name': 'mongodb', 'category': 'database', 'keywords': ['mongo', 'mongod']},
    {'name': 'redis', 'category': 'database', 'keywords': ['redisdb', 'redisserver']},
    {'name': 'sqlite', 'category': 'database', 'keywords': ['sqlite3']},
    {'name': 'oracle', 'category': 'database', 'keywords': ['oracledb']},
    {'name': 'sqlserver', 'category': 'database', 'keywords': ['mssql', 'sql-server']},
    {'name': 'cassandra', 'category': 'database', 'keywords': ['datastax']},
    {'name': 'elasticsearch', 'category': 'database', 'keywords': ['es']},
    {'name': 'dynamodb', 'category': 'database', 'keywords': ['aws-dynamo']},
    {'name': 'docker', 'category': 'devops', 'keywords': ['docker-compose', 'dockercompose']},
    {'name': 'kubernetes', 'category': 'devops', 'keywords': ['k8s', 'kube']},
    {'name': 'aws', 'category': 'devops', 'keywords': ['amazon web services', 'amazonaws']},
    {'name': 'azure', 'category': 'devops', 'keywords': ['microsoft azure', 'msazure']},
    {'name': 'gcp', 'category': 'devops', 'keywords': ['google cloud platform', 'google cloud']},
    {'name': 'terraform', 'category': 'devops', 'keywords': ['tf']},
    {'name': 'jenkins', 'category': 'devops', 'keywords': ['jenkins-ci']},
    {'name': 'gitlab-ci', 'category': 'devops', 'keywords': ['gitlabci', 'gitlab']},
    {'name': 'github-actions', 'category': 'devops', 'keywords': ['gh-actions', 'actions']},
    {'name': 'prometheus', 'category': 'devops', 'keywords': ['prom']},
    {'name': 'grafana', 'category': 'devops', 'keywords': ['graf']},
    {'name': 'pytorch', 'category': 'ai_ml', 'keywords': ['torch']},
    {'name': 'tensorflow', 'category': 'ai_ml', 'keywords': ['tf']},
    {'name': 'scikit-learn', 'category': 'ai_ml', 'keywords': ['sklearn', 'scikitlearn']},
    {'name': 'numpy', 'category': 'ai_ml', 'keywords': ['np']},
    {'name': 'pandas', 'category': 'ai_ml', 'keywords': ['pd']},
    {'name': 'spacy', 'category': 'ai_ml', 'keywords': ['spa-cy']},
    {'name': 'nltk', 'category': 'ai_ml', 'keywords': ['natural-language-toolkit']},
    {'name': 'transformers', 'category': 'ai_ml', 'keywords': ['huggingface', 'hf']},
    {'name': 'opencv', 'category': 'ai_ml', 'keywords': ['cv2']},
    {'name': 'xgboost', 'category': 'ai_ml', 'keywords': ['xgb']},
    {'name': 'lightgbm', 'category': 'ai_ml', 'keywords': ['lgbm']},
    {'name': 'rag', 'category': 'ai_ml', 'keywords': ['retrieval-augmented-generation', 'retrieval', 'vector-db']},
    {'name': 'agent', 'category': 'ai_ml', 'keywords': ['ai-agent', 'intelligent-agent', 'agent-framework']},
    {'name': 'mcp', 'category': 'ai_ml', 'keywords': ['model-context-protocol', 'context-protocol']},
    {'name': 'react-native', 'category': 'mobile', 'keywords': ['rn', 'reactnative']},
    {'name': 'flutter', 'category': 'mobile', 'keywords': ['dart-flutter']},
    {'name': 'ios', 'category': 'mobile', 'keywords': ['swift-ios', 'apple-ios']},
    {'name': 'android', 'category': 'mobile', 'keywords': ['android-studio', 'androiddev']},
    {'name': 'xcode', 'category': 'mobile', 'keywords': ['apple-xcode']},
    {'name': 'android-studio', 'category': 'mobile', 'keywords': ['androidstudio']},
    {'name': 'pytest', 'category': 'testing', 'keywords': ['py-test']},
    {'name': 'jest', 'category': 'testing', 'keywords': ['jestjs']},
    {'name': 'cypress', 'category': 'testing', 'keywords': ['cypress-io']},
    {'name': 'selenium', 'category': 'testing', 'keywords': ['selenium-webdriver']},
    {'name': 'playwright', 'category': 'testing', 'keywords': ['ms-playwright']},
    {'name': 'unittest', 'category': 'testing', 'keywords': ['python-unittest']},
    {'name': 'mock', 'category': 'testing', 'keywords': ['unittest-mock']},
]

def init_skills():
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    
    print("Initializing skill database...")
    db = next(get_db())
    
    existing_skills = {s.name.lower() for s in db.query(Skill).all()}
    print(f"Found {len(existing_skills)} existing skills")
    
    added_count = 0
    for skill_data in INITIAL_SKILLS:
        name_lower = skill_data['name'].lower()
        if name_lower not in existing_skills:
            skill = Skill(
                id=str(__import__('uuid').uuid4()),
                name=name_lower,
                category=skill_data['category'].lower(),
                keywords=skill_data['keywords']
            )
            db.add(skill)
            added_count += 1
    
    db.commit()
    print(f"Added {added_count} new skills")
    print(f"Total skills in database: {db.query(Skill).count()}")
    
    db.close()
    print("Skill initialization completed!")

if __name__ == "__main__":
    init_skills()