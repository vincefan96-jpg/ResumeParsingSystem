# 智能简历解析系统 - 技术设计文档(TDD)

---

## 1. 文档信息

| 项目 | 内容 |
|------|------|
| 文档版本 | V1.0 |
| 创建日期 | 2026年5月 |
| 产品名称 | 智能简历解析系统 |
| 文档状态 | 草案 |

---

## 2. 技术栈选择

| 分类 | 技术 | 版本 | 选型理由 |
|------|------|------|---------|
| 前端框架 | React | 18.x | 生态成熟，社区活跃，适合快速构建高质量UI |
| 前端语言 | TypeScript | 5.x | 类型安全，提高代码质量和开发效率 |
| 前端样式 | TailwindCSS | 3.x | 原子化CSS，快速构建响应式界面 |
| 前端状态管理 | React Context + useReducer | - | 轻量级方案，适合中等规模应用 |
| 后端框架 | FastAPI | 0.100+ | 高性能异步框架，自动生成API文档 |
| 后端语言 | Python | 3.11+ | AI/ML生态成熟，适合NLP模型集成 |
| 数据库 | PostgreSQL | 16.x | 关系型数据库，支持全文搜索 |
| 缓存 | Redis | 7.x | 高性能缓存，用于存储解析结果和会话 |
| NLP处理 | spaCy | 3.x | 工业级NLP库，支持实体识别和文本处理 |
| 向量计算 | scikit-learn | 1.3+ | 机器学习工具库，支持TF-IDF和余弦相似度 |
| 文件处理 | PyPDF2 / python-docx | - | 支持PDF和Word文档解析 |
| API文档 | Swagger UI | - | 自动生成，便于API测试和调试 |

---

## 3. 系统架构设计

### 3.1 整体架构图

```
┌─────────────────────────────────────────────────────────────────────┐
│                        前端应用层                                   │
│  [React Components] ── [React Context] ── [API Hooks]              │
└───────────────────────────┬─────────────────────────────────────────┘
                            │ HTTP/JSON
                            ▼
┌─────────────────────────────────────────────────────────────────────┐
│                        API网关层                                   │
│  [FastAPI] ── [JWT认证] ── [参数校验] ── [请求路由]                │
└───────────────────────────┬─────────────────────────────────────────┘
                            │ 内部调用
                            ▼
┌─────────────────────────────────────────────────────────────────────┐
│                        业务逻辑层                                   │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐          │
│  │ResumeSvc │  │MatchSvc  │  │UserSvc   │  │ReportSvc │          │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘          │
└───────┼─────────────┼─────────────┼─────────────┼─────────────────┘
        │             │             │             │
        ▼             ▼             ▼             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                        AI引擎层                                     │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐             │
│  │NLPParser    │  │SkillExtractor│  │VectorMatcher │             │
│  │(spaCy)      │  │(规则引擎)    │  │(scikit-learn)│             │
│  └──────────────┘  └──────────────┘  └──────────────┘             │
└───────────────────────────┬─────────────────────────────────────────┘
                            │ 数据存取
                            ▼
┌─────────────────────────────────────────────────────────────────────┐
│                        数据层                                       │
│  ┌────────────────┐           ┌────────────────┐                   │
│  │   PostgreSQL   │           │     Redis      │                   │
│  │ (主库:写入)    │           │ (缓存:读取)    │                   │
│  │ (从库:读取)    │           │ (会话:管理)    │                   │
│  └────────────────┘           └────────────────┘                   │
└─────────────────────────────────────────────────────────────────────┘
```

### 3.2 模块划分

| 模块 | 包路径 | 职责 |
|------|--------|------|
| **api** | `app/api/` | REST API定义和路由 |
| **service** | `app/service/` | 业务逻辑处理 |
| **ai** | `app/ai/` | NLP处理和匹配算法 |
| **repository** | `app/repository/` | 数据访问层 |
| **model** | `app/model/` | 数据库模型定义 |
| **schema** | `app/schema/` | API请求/响应结构 |
| **config** | `app/config/` | 配置管理 |
| **utils** | `app/utils/` | 工具函数 |

---

## 4. 数据库设计

### 4.1 ER图

```
                    ┌──────────────┐
                    │    User      │
                    ├──────────────┤
                    │ id (PK)      │
                    │ email        │
                    │ password     │
                    │ role         │
                    │ created_at   │
                    └──────┬───────┘
                           │ 1:N
                           ▼
                    ┌──────────────┐
                    │   Resume     │
                    ├──────────────┤
                    │ id (PK)      │
                    │ user_id (FK) │
                    │ filename     │
                    │ status       │
                    │ parsed_data  │
                    │ created_at   │
                    └──────┬───────┘
                           │ 1:N
                           ▼
                    ┌──────────────┐
                    │   Position   │
                    ├──────────────┤
                    │ id (PK)      │
                    │ user_id (FK) │
                    │ title        │
                    │ description  │
                    │ requirements │
                    │ created_at   │
                    └──────┬───────┘
                           │
           ┌───────────────┴───────────────┐
           ▼                               ▼
    ┌──────────────┐               ┌──────────────┐
    │  MatchResult │               │   Skill      │
    ├──────────────┤               ├──────────────┤
    │ id (PK)      │               │ id (PK)      │
    │ resume_id    │               │ name         │
    │ position_id  │               │ category     │
    │ score        │               │ keywords     │
    │ details      │               │ created_at   │
    │ created_at   │               └──────────────┘
    └──────────────┘
```

### 4.2 核心表结构

**表: users**

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | UUID | PRIMARY KEY | 用户唯一标识 |
| email | VARCHAR(255) | UNIQUE, NOT NULL | 用户邮箱 |
| password_hash | VARCHAR(255) | NOT NULL | 密码哈希 |
| role | VARCHAR(50) | NOT NULL, DEFAULT 'user' | 用户角色 |
| name | VARCHAR(100) | | 用户姓名 |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | 创建时间 |
| updated_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | 更新时间 |

**表: resumes**

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | UUID | PRIMARY KEY | 简历唯一标识 |
| user_id | UUID | FOREIGN KEY | 所属用户 |
| filename | VARCHAR(255) | NOT NULL | 原始文件名 |
| file_path | VARCHAR(500) | NOT NULL | 文件存储路径 |
| status | VARCHAR(50) | NOT NULL, DEFAULT 'pending' | 解析状态 |
| parsed_data | JSONB | | 解析后的结构化数据 |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | 创建时间 |

**表: positions**

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | UUID | PRIMARY KEY | 职位唯一标识 |
| user_id | UUID | FOREIGN KEY | 创建用户 |
| title | VARCHAR(200) | NOT NULL | 职位名称 |
| company | VARCHAR(200) | | 公司名称 |
| description | TEXT | | 职位描述 |
| requirements | JSONB | | 职位要求 |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | 创建时间 |

**表: match_results**

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | UUID | PRIMARY KEY | 匹配结果唯一标识 |
| resume_id | UUID | FOREIGN KEY | 简历ID |
| position_id | UUID | FOREIGN KEY | 职位ID |
| score | DECIMAL(5,2) | NOT NULL | 匹配分数(0-100) |
| details | JSONB | | 匹配详情 |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | 创建时间 |

**表: skills**

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | SERIAL | PRIMARY KEY | 技能唯一标识 |
| name | VARCHAR(100) | UNIQUE, NOT NULL | 技能名称 |
| category | VARCHAR(100) | NOT NULL | 技能分类 |
| keywords | TEXT[] | | 相关关键词 |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | 创建时间 |

---

## 5. API接口设计

### 5.1 认证接口

| API路径 | HTTP方法 | Controller | 功能描述 |
|---------|----------|------------|---------|
| `/api/auth/register` | POST | AuthController | 用户注册 |
| `/api/auth/login` | POST | AuthController | 用户登录 |
| `/api/auth/me` | GET | AuthController | 获取当前用户信息 |

#### POST /api/auth/register

```json
// 请求体
{
  "email": "user@example.com",
  "password": "string(min:8)",
  "name": "string"
}

// 成功响应 (201)
{
  "id": "uuid",
  "email": "user@example.com",
  "name": "string",
  "role": "user",
  "created_at": "2024-01-01T00:00:00Z"
}
```

#### POST /api/auth/login

```json
// 请求体
{
  "email": "user@example.com",
  "password": "string"
}

// 成功响应 (200)
{
  "access_token": "jwt_token",
  "token_type": "Bearer",
  "expires_in": 3600
}
```

### 5.2 简历接口

| API路径 | HTTP方法 | Controller | 功能描述 |
|---------|----------|------------|---------|
| `/api/resumes` | POST | ResumeController | 上传简历 |
| `/api/resumes` | GET | ResumeController | 获取简历列表 |
| `/api/resumes/{id}` | GET | ResumeController | 获取简历详情 |
| `/api/resumes/{id}` | DELETE | ResumeController | 删除简历 |

#### POST /api/resumes

```json
// 请求体 (multipart/form-data)
{
  "file": "file (PDF/Word)",
  "name": "string (可选)"
}

// 成功响应 (201)
{
  "id": "uuid",
  "filename": "resume.pdf",
  "status": "pending",
  "created_at": "2024-01-01T00:00:00Z"
}
```

#### GET /api/resumes/{id}

```json
// 成功响应 (200)
{
  "id": "uuid",
  "filename": "resume.pdf",
  "status": "completed",
  "parsed_data": {
    "name": "张三",
    "email": "zhangsan@example.com",
    "phone": "13800138000",
    "education": [
      {"degree": "本科", "major": "计算机科学", "school": "XX大学"}
    ],
    "skills": ["Python", "Java", "SQL"],
    "experience": [
      {"company": "XX公司", "position": "后端开发", "duration": "3年"}
    ]
  },
  "created_at": "2024-01-01T00:00:00Z"
}
```

### 5.3 职位接口

| API路径 | HTTP方法 | Controller | 功能描述 |
|---------|----------|------------|---------|
| `/api/positions` | POST | PositionController | 创建职位 |
| `/api/positions` | GET | PositionController | 获取职位列表 |
| `/api/positions/{id}` | GET | PositionController | 获取职位详情 |
| `/api/positions/{id}` | PUT | PositionController | 更新职位 |
| `/api/positions/{id}` | DELETE | PositionController | 删除职位 |

#### POST /api/positions

```json
// 请求体
{
  "title": "后端开发工程师",
  "company": "XX科技",
  "description": "负责后端系统开发...",
  "requirements": {
    "skills": ["Python", "FastAPI", "PostgreSQL"],
    "experience": "3年以上",
    "education": "本科及以上"
  }
}

// 成功响应 (201)
{
  "id": "uuid",
  "title": "后端开发工程师",
  "company": "XX科技",
  "requirements": {...},
  "created_at": "2024-01-01T00:00:00Z"
}
```

### 5.4 匹配接口

| API路径 | HTTP方法 | Controller | 功能描述 |
|---------|----------|------------|---------|
| `/api/match` | POST | MatchController | 执行简历与职位匹配 |
| `/api/match/{resume_id}/positions` | GET | MatchController | 获取简历的匹配结果 |

#### POST /api/match

```json
// 请求体
{
  "resume_id": "uuid",
  "position_id": "uuid"
}

// 成功响应 (200)
{
  "id": "uuid",
  "resume_id": "uuid",
  "position_id": "uuid",
  "score": 85.5,
  "details": {
    "skill_match": 90,
    "experience_match": 80,
    "education_match": 95,
    "missing_skills": ["Redis", "Docker"],
    "matched_skills": ["Python", "FastAPI", "PostgreSQL"]
  },
  "created_at": "2024-01-01T00:00:00Z"
}
```

---

## 6. 核心类与方法设计

### 6.1 ResumeService 类

| 方法名 | 功能描述 | 参数 | 返回值 |
|--------|---------|------|--------|
| `upload_resume(user_id, file)` | 上传简历文件 | `user_id`: UUID, `file`: UploadFile | Resume对象 |
| `parse_resume(resume_id)` | 解析简历内容 | `resume_id`: UUID | 解析后的JSON数据 |
| `get_resume(resume_id)` | 获取简历详情 | `resume_id`: UUID | Resume对象 |
| `list_resumes(user_id)` | 获取用户简历列表 | `user_id`: UUID | Resume列表 |
| `delete_resume(resume_id)` | 删除简历 | `resume_id`: UUID | None |

### 6.2 MatchService 类

| 方法名 | 功能描述 | 参数 | 返回值 |
|--------|---------|------|--------|
| `match(resume_id, position_id)` | 执行匹配 | `resume_id`: UUID, `position_id`: UUID | MatchResult对象 |
| `batch_match(resume_id, position_ids)` | 批量匹配 | `resume_id`: UUID, `position_ids`: List[UUID] | MatchResult列表 |
| `get_match_results(resume_id)` | 获取匹配结果 | `resume_id`: UUID | MatchResult列表 |

### 6.3 NLPParser 类

| 方法名 | 功能描述 | 参数 | 返回值 |
|--------|---------|------|--------|
| `extract_text(file_path)` | 从文件提取文本 | `file_path`: str | 纯文本内容 |
| `parse(text)` | 解析文本提取实体 | `text`: str | 结构化数据 |
| `extract_entities(text)` | 提取命名实体 | `text`: str | 实体列表 |
| `extract_skills(text)` | 提取技能关键词 | `text`: str | 技能列表 |

### 6.4 VectorMatcher 类

| 方法名 | 功能描述 | 参数 | 返回值 |
|--------|---------|------|--------|
| `vectorize(text)` | 将文本向量化 | `text`: str | 向量数组 |
| `calculate_similarity(vec1, vec2)` | 计算余弦相似度 | `vec1`, `vec2`: 向量数组 | 相似度分数 |
| `match(resume_data, position_data)` | 执行完整匹配 | `resume_data`, `position_data`: dict | 匹配结果 |

---

## 7. 部署与集成方案

### 7.1 目录结构

```
backend/
├── app/
│   ├── api/              # API路由
│   │   ├── auth.py       # 认证接口
│   │   ├── resume.py     # 简历接口
│   │   ├── position.py   # 职位接口
│   │   └── match.py      # 匹配接口
│   ├── service/          # 业务服务
│   │   ├── auth.py
│   │   ├── resume.py
│   │   ├── position.py
│   │   └── match.py
│   ├── ai/               # AI引擎
│   │   ├── parser.py     # NLP解析器
│   │   ├── matcher.py    # 匹配器
│   │   └── skills.py     # 技能提取
│   ├── repository/       # 数据访问层
│   ├── model/            # 数据库模型
│   ├── schema/           # API schema
│   ├── config/           # 配置
│   ├── utils/            # 工具函数
│   └── main.py           # 入口文件
├── tests/                # 测试
├── requirements.txt      # 依赖
└── Dockerfile            # Docker配置
```

### 7.2 环境变量配置

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| DATABASE_URL | PostgreSQL连接URL | postgresql://user:pass@localhost/db |
| REDIS_URL | Redis连接URL | redis://localhost:6379 |
| JWT_SECRET_KEY | JWT密钥 | - |
| JWT_ALGORITHM | JWT算法 | HS256 |
| JWT_EXPIRE_MINUTES | Token有效期(分钟) | 60 |
| UPLOAD_DIR | 文件上传目录 | ./uploads |

### 7.3 Docker Compose配置

```yaml
version: '3.8'
services:
  web:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:password@db/resume_db
      - REDIS_URL=redis://redis:6379
    depends_on:
      - db
      - redis
  
  db:
    image: postgres:16
    environment:
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=password
      - POSTGRES_DB=resume_db
    volumes:
      - postgres_data:/var/lib/postgresql/data
  
  redis:
    image: redis:7
    volumes:
      - redis_data:/data

volumes:
  postgres_data:
  redis_data:
```

---

## 8. 安全方案

### 8.1 认证与授权

| 安全措施 | 实现方式 |
|---------|---------|
| 用户认证 | JWT Token |
| 密码存储 | BCrypt哈希 |
| 权限控制 | 基于角色的访问控制(RBAC) |
| 请求频率限制 | Redis实现Rate Limiting |

### 8.2 数据安全

| 安全措施 | 实现方式 |
|---------|---------|
| 数据传输 | HTTPS/TLS |
| 敏感数据存储 | AES-256加密 |
| 简历文件存储 | 加密存储 |
| 数据备份 | 定时备份到云存储 |

### 8.3 输入验证

| 验证类型 | 实现方式 |
|---------|---------|
| 参数校验 | Pydantic模型 |
| 文件类型验证 | 白名单校验 |
| 文件大小限制 | 配置最大文件大小 |
| SQL注入防护 | ORM框架 |

---

## 9. 代码安全性

### 9.1 风险识别

| 风险类型 | 风险描述 | 关联模块 |
|---------|---------|---------|
| 路径遍历 | 文件上传时可能访问系统敏感文件 | `ResumeService.upload_resume` |
| 拒绝服务 | 上传超大文件导致服务崩溃 | `ResumeService.upload_resume` |
| 数据泄露 | 简历内容包含个人敏感信息 | 所有涉及简历的模块 |
| JWT伪造 | Token被伪造或篡改 | `AuthService` |
| SQL注入 | 恶意SQL语句注入 | 所有Repository模块 |

### 9.2 解决方案

| 风险类型 | 解决方案 | 实施位置 |
|---------|---------|---------|
| 路径遍历 | 使用安全的文件名生成策略，禁止路径遍历字符 | `app/service/resume.py` |
| 拒绝服务 | 配置文件大小上限，使用异步处理 | `app/config/settings.py` |
| 数据泄露 | 加密存储敏感字段，传输使用HTTPS | `app/model/`, `app/config/` |
| JWT伪造 | 使用强密钥，设置合理过期时间 | `app/service/auth.py` |
| SQL注入 | 使用ORM框架，禁止拼接SQL | `app/repository/` |

---

## 10. 测试策略

### 10.1 测试类型

| 测试类型 | 覆盖范围 | 工具 |
|---------|---------|------|
| 单元测试 | 单个函数/方法 | pytest |
| 集成测试 | API接口 | pytest + requests |
| 端到端测试 | 完整业务流程 | Playwright |
| AI模型测试 | NLP解析准确率 | pytest |

### 10.2 测试覆盖率目标

| 模块 | 覆盖率目标 |
|------|----------|
| API层 | ≥80% |
| Service层 | ≥85% |
| AI引擎层 | ≥90% |
| Repository层 | ≥80% |