# 智能简历解析系统

基于人工智能技术的智能简历解析与职位匹配平台，帮助求职者优化简历、精准匹配职位，帮助招聘方高效筛选候选人。

## 项目简介

**核心价值主张**：让求职更精准，让招聘更高效

本系统提供以下核心能力：
- **简历智能解析**：自动提取姓名、学历、技能、工作经验等关键信息
- **职位匹配**：基于 TF-IDF 和余弦相似度的智能匹配算法
- **技能差距分析**：分析简历技能与职位需求的差距
- **优化建议**：根据职位需求提供简历优化建议
- **可视化报告**：生成多维度的匹配分析报告

## 技术栈

### 前端
- **React 18** + **TypeScript** — 现代化 UI 框架
- **Vite** — 快速构建工具
- **Tailwind CSS** — 原子化样式框架
- **React Router v6** — 前端路由

### 后端
- **Python 3.11** + **FastAPI** — 高性能异步 Web 框架
- **SQLAlchemy** + **PostgreSQL** — 数据持久化
- **Redis** — 缓存与加速
- **scikit-learn** (TF-IDF + Cosine Similarity) — 文本匹配算法
- **PyPDF2 / python-docx** — 文件解析
- **JWT** — 身份认证

### 部署
- **Docker** + **Docker Compose** — 容器化部署

## 快速开始

### 环境要求

- Python 3.11+
- Node.js 18+
- PostgreSQL 16+
- Redis 7+

### 后端启动

```bash
# 1. 进入后端目录
cd backend

# 2. 安装依赖
pip install -r requirements.txt

# 3. 配置环境变量（编辑 .env 文件）
# DATABASE_URL=postgresql://postgres:password@localhost:5432/resume_db
# REDIS_URL=redis://localhost:6379/0
# JWT_SECRET_KEY=your-secret-key

# 4. 初始化技能数据
python init_skills.py

# 5. 启动服务（开发模式）
python start.py
```

后端服务默认运行在 `http://localhost:8000`，API 文档访问 `http://localhost:8000/docs`。

### 前端启动

```bash
# 1. 安装依赖
npm install

# 2. 启动开发服务器
npm run dev
```

前端默认运行在 `http://localhost:5173`。

### Docker 部署

```bash
docker-compose up -d
```

## 项目结构

```
ResumeParsingSystem/
├── backend/                      # 后端服务
│   ├── app/
│   │   ├── ai/                   # AI 核心模块
│   │   │   ├── parser.py         # NLP 简历解析引擎
│   │   │   ├── matcher.py        # 向量匹配算法
│   │   │   ├── skills.py         # 技能提取器
│   │   │   └── suggestion.py     # 优化建议生成器
│   │   ├── api/                  # REST API 路由
│   │   │   ├── auth.py           # 认证接口
│   │   │   ├── resume.py         # 简历管理接口
│   │   │   ├── position.py       # 职位管理接口
│   │   │   ├── match.py          # 匹配接口
│   │   │   └── skill.py          # 技能接口
│   │   ├── model/                # 数据模型
│   │   │   ├── user.py           # 用户模型
│   │   │   ├── resume.py         # 简历模型
│   │   │   ├── position.py       # 职位模型
│   │   │   ├── match_result.py   # 匹配结果模型
│   │   │   └── skill.py          # 技能模型
│   │   ├── schema/               # Pydantic 数据校验
│   │   ├── service/              # 业务逻辑层
│   │   ├── repository/           # 数据访问层
│   │   ├── utils/                # 工具模块
│   │   │   └── redis.py          # Redis 缓存工具
│   │   ├── config/
│   │   │   └── settings.py       # 应用配置
│   │   ├── database.py           # 数据库连接
│   │   └── main.py               # FastAPI 入口
│   ├── uploads/                  # 简历上传目录
│   ├── Dockerfile
│   ├── init_skills.py            # 技能数据初始化
│   ├── requirements.txt
│   ├── start.py                  # 开发模式启动
│   └── start_prod.py             # 生产模式启动
├── src/                          # 前端源码
│   ├── components/
│   │   ├── Header.tsx            # 顶部导航栏
│   │   └── Sidebar.tsx           # 侧边栏
│   ├── context/
│   │   └── AuthContext.tsx       # 认证上下文
│   ├── pages/
│   │   ├── AuthPage.tsx          # 登录/注册页
│   │   ├── Dashboard.tsx         # 仪表盘
│   │   ├── ResumeUpload.tsx      # 简历上传
│   │   ├── ResumeList.tsx        # 简历列表
│   │   ├── PositionList.tsx      # 职位管理
│   │   ├── MatchResult.tsx       # 匹配结果
│   │   └── SearchResults.tsx     # 搜索结果
│   ├── services/
│   │   └── api.ts                # API 请求封装
│   ├── App.tsx                   # 应用入口
│   ├── main.tsx                  # 渲染入口
│   └── index.css                 # 全局样式
├── dist/                         # 前端构建产物
├── public/                       # 静态资源
├── docker-compose.yml            # Docker Compose 配置
├── .env                          # 环境变量
├── package.json
├── vite.config.ts
├── tsconfig.json
└── tailwind.config.js
```

## API 概览

| 模块 | 方法 | 路径 | 说明 |
|------|------|------|------|
| 认证 | POST | `/api/auth/register` | 用户注册 |
| 认证 | POST | `/api/auth/login` | 用户登录 |
| 简历 | POST | `/api/resumes/` | 上传简历 |
| 简历 | POST | `/api/resumes/batch` | 批量上传简历 |
| 简历 | GET | `/api/resumes/` | 简历列表 |
| 简历 | GET | `/api/resumes/search?keyword=` | 搜索简历 |
| 简历 | GET | `/api/resumes/{id}` | 简历详情 |
| 简历 | DELETE | `/api/resumes/{id}` | 删除简历 |
| 职位 | POST | `/api/positions/` | 创建职位 |
| 职位 | GET | `/api/positions/` | 职位列表 |
| 职位 | GET | `/api/positions/search?keyword=` | 搜索职位 |
| 职位 | GET | `/api/positions/{id}` | 职位详情 |
| 匹配 | POST | `/api/match/` | 执行匹配 |
| 匹配 | GET | `/api/match/{resume_id}/positions` | 获取匹配结果 |
| 匹配 | GET | `/api/match/history` | 匹配历史 |
| 技能 | GET | `/api/skills/` | 技能列表 |

## 匹配算法说明

职位匹配基于多维度的智能分析：

| 维度 | 权重 | 说明 |
|------|------|------|
| 技能匹配 | 40% | TF-IDF 向量化后的余弦相似度计算 |
| 工作经验 | 30% | 工作年限对比与经验相关性分析 |
| 学历背景 | 20% | 学历层次匹配（大专/本科/硕士/博士） |
| 其他因素 | 10% | 项目经验、证书等综合评估 |

系统还提供 Redis 缓存加速，匹配结果缓存 30 分钟，避免重复计算。

## 核心功能截图

### 仪表盘
展示简历数量、匹配统计、今日新增等关键指标。

### 简历解析
支持 PDF/DOCX 格式上传，自动提取姓名、联系方式、教育背景、工作经历、技能标签。

### 职位匹配
选择简历与目标职位，系统返回 0-100 分的匹配评分及详细的维度分析。

### 优化建议
根据匹配结果，自动生成技能提升、经验补充、学历匹配等个性化建议。

## 开发说明

### 代码风格
- 前端遵循 TypeScript + React Hooks 最佳实践
- 后端采用分层架构（API → Service → Repository → Model）
- AI 模块独立封装，便于扩展和替换

### 数据流
```
用户上传简历 → NLP解析引擎提取信息 → 数据持久化
用户录入职位 → 保存职位要求
选择简历+职位 → 匹配算法计算 → Redis缓存
返回匹配评分 + 维度分析 + 优化建议
```

## License

MIT
