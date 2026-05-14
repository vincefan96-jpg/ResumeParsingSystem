import re
from typing import Dict, Any, List, Optional, Tuple
import PyPDF2
from docx import Document
from sqlalchemy.orm import Session

class NLPParser:
    def __init__(self, db: Session = None):
        self.db = db
        self.name_patterns = [
            r'姓\s*名\s*[：:]\s*([\u4e00-\u9fa5]{2,4})\s*',
            r'name\s*[：:]\s*([\u4e00-\u9fa5]{2,4})\s*',
            r'([\u4e00-\u9fa5]{2,4})\s*(男|女)\s*\d{4}',
            r'([\u4e00-\u9fa5]{2,4})\s*\d{4}年\s*(男|女)',
            r'([\u4e00-\u9fa5]{2,4})\s*求职意向',
            r'([\u4e00-\u9fa5]{2,4})\s*应聘',
            r'([\u4e00-\u9fa5]{2,4})\s*期望薪资',
            r'([\u4e00-\u9fa5]{2,4})\s*工作经验',
            r'^([\u4e00-\u9fa5]{2,4})\s*$',
            r'^([\u4e00-\u9fa5]{2,4})$',
        ]
        
        self.email_patterns = [
            r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}',
            r'email\s*[：:]\s*[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}',
            r'mail\s*[：:]\s*[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}',
        ]
        
        self.phone_patterns = [
            r'1[3-9]\d{9}',
            r'\+?86\s*1[3-9]\d{9}',
            r'电话\s*[：:]\s*1[3-9]\d{9}',
            r'手机\s*[：:]\s*1[3-9]\d{9}',
            r'mobile\s*[：:]\s*1[3-9]\d{9}',
            r'phone\s*[：:]\s*1[3-9]\d{9}',
            r'联系电话\s*[：:]\s*1[3-9]\d{9}',
            r'\(?0\d{2,3}\)?[-\s]?1[3-9]\d{9}',
        ]
        
        self.education_patterns = [
            r'([\u4e00-\u9fa5]+大学|[\u4e00-\u9fa5]+学院|[\u4e00-\u9fa5]+职业技术学院).*?(本科|硕士|博士|大专|研究生|学士|硕士|博士)',
            r'(本科|硕士|博士|大专|研究生|学士|硕士|博士).*?([\u4e00-\u9fa5]+大学|[\u4e00-\u9fa5]+学院)',
            r'毕业院校\s*[：:]\s*([\u4e00-\u9fa5]+大学|[\u4e00-\u9fa5]+学院)',
            r'学历\s*[：:]\s*(本科|硕士|博士|大专|研究生)',
            r'(本科|硕士|博士|大专|研究生)\s*学历',
        ]
        
        self.experience_patterns = [
            r'([\u4e00-\u9fa5a-zA-Z0-9]+(公司|集团|科技|有限|股份|责任|网络|信息|软件|技术)).*?(\d{4}年\d{1,2}月?).*?(\d{4}年\d{1,2}月?|至今|现在)',
            r'(\d{4}年\d{1,2}月?).*?(\d{4}年\d{1,2}月?|至今|现在).*?([\u4e00-\u9fa5a-zA-Z0-9]+(公司|集团|科技|有限|股份))',
            r'工作经历.*?(\d{4}年).*?([\u4e00-\u9fa5a-zA-Z0-9]+公司)',
        ]
        
        self.degree_map = {
            '学士': '本科',
            '硕士': '硕士',
            '博士': '博士',
            '大专': '大专',
            '本科': '本科',
            '研究生': '硕士',
            '研究生学历': '硕士',
        }
    
    def extract_text_from_pdf(self, file_path: str) -> str:
        text = ""
        try:
            with open(file_path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n\n"
        except Exception as e:
            print(f"Error reading PDF: {e}")
        
        text = self._clean_text(text)
        return text
    
    def extract_text_from_docx(self, file_path: str) -> str:
        text = ""
        try:
            doc = Document(file_path)
            for para in doc.paragraphs:
                if para.text.strip():
                    text += para.text + "\n"
            
            for table in doc.tables:
                for row in table.rows:
                    row_text = []
                    for cell in row.cells:
                        if cell.text.strip():
                            row_text.append(cell.text)
                    if row_text:
                        text += " ".join(row_text) + "\n"
        except Exception as e:
            print(f"Error reading DOCX: {e}")
        
        text = self._clean_text(text)
        return text
    
    def extract_text(self, file_path: str) -> str:
        if not file_path:
            return ""
        
        try:
            if file_path.lower().endswith('.pdf'):
                return self.extract_text_from_pdf(file_path)
            elif file_path.lower().endswith('.docx'):
                return self.extract_text_from_docx(file_path)
            elif file_path.lower().endswith('.txt'):
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    return self._clean_text(f.read())
            else:
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        return self._clean_text(f.read())
                except Exception:
                    return self.extract_text_from_pdf(file_path)
        except Exception as e:
            print(f"Error extracting text from {file_path}: {e}")
            return ""
    
    def _clean_text(self, text: str) -> str:
        text = re.sub(r'\r\n', '\n', text)
        text = re.sub(r'\r', '\n', text)
        text = re.sub(r'\n{3,}', '\n\n', text)
        text = re.sub(r'[ \t]+', ' ', text)
        text = re.sub(r'(\n )+', '\n', text)
        text = text.strip()
        return text
    
    def extract_name(self, text: str) -> Optional[str]:
        if not text:
            return None
        
        for pattern in self.name_patterns:
            match = re.search(pattern, text)
            if match:
                name = match.group(1).strip()
                if self._is_valid_name(name):
                    return name
        
        return self._extract_name_fallback(text)
    
    def _is_valid_name(self, name: str) -> bool:
        if not name:
            return False
        if len(name) < 2 or len(name) > 4:
            return False
        if not re.match(r'^[\u4e00-\u9fa5]+$', name):
            return False
        
        invalid_names = ['公司', '大学', '学院', '专业', '学历', '工作', '经验', '求职', '意向', '期望', '薪资', '联系', '电话', '邮箱', '地址']
        return name not in invalid_names
    
    def _extract_name_fallback(self, text: str) -> Optional[str]:
        lines = text.split('\n')
        for line in lines[:5]:
            line = line.strip()
            match = re.match(r'^([\u4e00-\u9fa5]{2,4})\s*$', line)
            if match and self._is_valid_name(match.group(1)):
                return match.group(1)
        
        return None
    
    def extract_email(self, text: str) -> Optional[str]:
        if not text:
            return None
        
        for pattern in self.email_patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                email = match if isinstance(match, str) else match[-1]
                if self._is_valid_email(email):
                    return email
        
        return None
    
    def _is_valid_email(self, email: str) -> bool:
        if not email:
            return False
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    def extract_phone(self, text: str) -> Optional[str]:
        if not text:
            return None
        
        for pattern in self.phone_patterns:
            match = re.search(pattern, text)
            if match:
                phone = ''.join([c for c in match.group(0) if c.isdigit()])
                if len(phone) == 11 and phone.startswith('1'):
                    return phone
                elif len(phone) >= 11:
                    return phone[-11:]
        
        return None
    
    def extract_education(self, text: str) -> List[Dict[str, str]]:
        if not text:
            return []
        
        education = []
        seen_combinations = set()
        
        for pattern in self.education_patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                school = ""
                degree = ""
                
                if len(match) >= 2:
                    if match[0] in self.degree_map:
                        degree = self.degree_map[match[0]]
                        school = match[1]
                    elif match[1] in self.degree_map:
                        degree = self.degree_map[match[1]]
                        school = match[0]
                    else:
                        school = match[0]
                
                if school or degree:
                    key = (school, degree)
                    if key not in seen_combinations:
                        seen_combinations.add(key)
                        education.append({
                            'school': school.strip(),
                            'degree': degree.strip()
                        })
        
        return education
    
    def extract_experience(self, text: str) -> List[Dict[str, str]]:
        if not text:
            return []
        
        experience = []
        seen_companies = set()
        
        for pattern in self.experience_patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                company = ""
                start_date = ""
                end_date = ""
                
                if len(match) >= 3:
                    if re.match(r'\d{4}', match[1]):
                        company = match[0]
                        start_date = match[1]
                        end_date = match[2]
                    else:
                        company = match[2]
                        start_date = match[0]
                        end_date = match[1]
                elif len(match) >= 2:
                    company = match[0]
                    if re.match(r'\d{4}', match[1]):
                        start_date = match[1]
                
                company = self._clean_company_name(company)
                
                if company and company not in seen_companies:
                    seen_companies.add(company)
                    experience.append({
                        'company': company,
                        'start_date': start_date,
                        'end_date': end_date
                    })
        
        return sorted(experience, key=lambda x: x.get('start_date', ''))
    
    def _clean_company_name(self, name: str) -> str:
        if not name:
            return ""
        
        name = name.strip()
        name = re.sub(r'\s+', '', name)
        
        suffixes = ['有限公司', '责任公司', '股份有限公司', '集团有限公司', '科技有限公司', '技术有限公司']
        for suffix in suffixes:
            if name.endswith(suffix):
                name = name[:-len(suffix)]
        
        return name[:50]
    
    def extract_job_title(self, text: str) -> Optional[str]:
        patterns = [
            r'求职意向\s*[：:]\s*([\u4e00-\u9fa5a-zA-Z]+)',
            r'应聘职位\s*[：:]\s*([\u4e00-\u9fa5a-zA-Z]+)',
            r'期望职位\s*[：:]\s*([\u4e00-\u9fa5a-zA-Z]+)',
            r'目标职位\s*[：:]\s*([\u4e00-\u9fa5a-zA-Z]+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()
        
        return None
    
    def extract_salary(self, text: str) -> Optional[str]:
        patterns = [
            r'期望薪资\s*[：:]\s*([\u4e00-\u9fa50-9kK]+)',
            r'薪资要求\s*[：:]\s*([\u4e00-\u9fa50-9kK]+)',
            r'薪资期望\s*[：:]\s*([\u4e00-\u9fa50-9kK]+)',
            r'(\d{1,3}[kK]-?\d{1,3}[kK])',
            r'(\d{1,3}k以上)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()
        
        return None
    
    def parse(self, text: str) -> Dict[str, Any]:
        from app.ai.skills import SkillExtractor
        
        skill_extractor = SkillExtractor(self.db)
        
        return {
            'name': self.extract_name(text),
            'email': self.extract_email(text),
            'phone': self.extract_phone(text),
            'education': self.extract_education(text),
            'experience': self.extract_experience(text),
            'skills': skill_extractor.extract_skills(text),
            'job_title': self.extract_job_title(text),
            'salary': self.extract_salary(text),
        }
    
    def parse_with_confidence(self, text: str) -> Dict[str, Any]:
        from app.ai.skills import SkillExtractor
        
        skill_extractor = SkillExtractor(self.db)
        
        result = {
            'name': {'value': self.extract_name(text), 'confidence': self._calculate_name_confidence(text)},
            'email': {'value': self.extract_email(text), 'confidence': 1.0 if self.extract_email(text) else 0.0},
            'phone': {'value': self.extract_phone(text), 'confidence': 1.0 if self.extract_phone(text) else 0.0},
            'education': {'value': self.extract_education(text), 'confidence': self._calculate_education_confidence(text)},
            'experience': {'value': self.extract_experience(text), 'confidence': self._calculate_experience_confidence(text)},
            'skills': skill_extractor.extract_skills_with_confidence(text),
            'job_title': {'value': self.extract_job_title(text), 'confidence': 0.8 if self.extract_job_title(text) else 0.0},
            'salary': {'value': self.extract_salary(text), 'confidence': 0.9 if self.extract_salary(text) else 0.0},
        }
        
        return result
    
    def _calculate_name_confidence(self, text: str) -> float:
        name = self.extract_name(text)
        if not name:
            return 0.0
        
        lines = text.split('\n')[:3]
        for line in lines:
            if name in line:
                if re.match(r'^[\u4e00-\u9fa5]{2,4}$', line.strip()):
                    return 0.9
                elif '姓名' in line or 'name' in line.lower():
                    return 0.85
        
        return 0.7
    
    def _calculate_education_confidence(self, text: str) -> float:
        education = self.extract_education(text)
        if not education:
            return 0.0
        
        score = 0.5
        if any(e.get('school') for e in education):
            score += 0.3
        if any(e.get('degree') for e in education):
            score += 0.2
        
        return min(score, 1.0)
    
    def _calculate_experience_confidence(self, text: str) -> float:
        experience = self.extract_experience(text)
        if not experience:
            return 0.0
        
        score = 0.5
        for exp in experience:
            if exp.get('start_date'):
                score += 0.15
            if exp.get('end_date'):
                score += 0.15
        
        return min(score, 1.0)