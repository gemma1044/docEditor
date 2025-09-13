# AI 文档编辑器

基于 LangGraph 构建的智能文档编辑器，实现"文档即数据"的核心理念。

## 项目结构

```
ai-doc-editor/
├── backend/                 # 后端服务
│   ├── models/             # 数据模型
│   │   ├── __init__.py
│   │   └── document.py     # 文档数据结构
│   ├── services/           # 业务服务
│   │   ├── __init__.py
│   │   ├── ai_capabilities.py    # AI 原子能力
│   │   ├── document_parser.py    # 文档解析
│   │   ├── langgraph_service.py  # LangGraph 工作流
│   │   └── node_operations.py    # 节点操作
│   ├── api/               # API 接口
│   │   ├── __init__.py
│   │   ├── documents.py   # 文档相关接口
│   │   └── ai_operations.py # AI 操作接口
│   ├── config/            # 配置
│   │   ├── __init__.py
│   │   └── settings.py
│   ├── utils/            # 工具函数
│   │   ├── __init__.py
│   │   └── helpers.py
│   ├── tests/            # 测试文件
│   ├── requirements.txt  # Python 依赖
│   └── main.py          # 应用入口
├── frontend/            # 前端应用
│   ├── src/
│   │   ├── components/  # React 组件
│   │   │   ├── Editor/  # 编辑器组件
│   │   │   ├── Sidebar/ # 侧边栏组件
│   │   │   └── AIChat/  # AI 聊天组件
│   │   ├── services/    # 前端服务
│   │   ├── types/       # TypeScript 类型
│   │   ├── utils/       # 工具函数
│   │   └── App.tsx
│   ├── package.json
│   └── tsconfig.json
├── docker/              # Docker 配置
├── docs/               # 项目文档
└── README.md
```

## 核心功能

### 🎯 文档即数据
- 将文档表示为 JSON 树结构
- 每个节点都有唯一 ID 和类型
- 支持标题、段落、列表等节点类型

### 🤖 AI 原子能力
- **扩写**: 基于上下文的内容扩展
- **总结**: 智能内容摘要
- **精炼**: 删除冗余，提升表达
- **生成标题**: 自动生成合适的标题
- **内容合并**: 智能判断段落合并

### 🔄 序列迁移
- 零成本的节点移动
- 拖拽式结构调整
- 保持内容完整性

### 🎨 智能整理
- 自动添加标题
- 段落智能合并
- 废话识别和清理

## 技术栈

### 后端
- **FastAPI**: 高性能异步 Web 框架
- **LangGraph**: AI 工作流编排
- **PostgreSQL**: 关系型数据库 + JSONB 支持
- **SQLAlchemy**: ORM 和数据库抽象层
- **Pydantic**: 数据验证和序列化

### 前端
- **React + TypeScript**: 用户界面
- **Tiptap**: 结构化富文本编辑器
- **TailwindCSS**: 样式框架
- **Vite**: 前端构建工具

### AI 服务
- **OpenAI GPT-4**: 主要语言模型
- **LangGraph ToolNode**: AI 原子操作
- **上下文感知**: 智能内容理解

## 开发进度

- ✅ 项目架构设计
- ✅ 数据模型定义 (PostgreSQL + SQLAlchemy)
- ✅ AI 原子能力设计 (LangGraph ToolNode)
- ✅ LangGraph 工作流实现
- ✅ 文档解析引擎 (Markdown/纯文本)
- ✅ 序列迁移功能 (零成本节点移动)
- ✅ 智能整理功能 (自动标题、段落合并)
- ✅ FastAPI 后端接口开发
- ✅ 后端功能验证 (100% 通过)
- ✅ 前端编辑器集成 (Tiptap + React)
- ✅ 三栏式 UI 布局 (文档库-编辑器-AI助手)
- ⏳ 前后端联调测试
- ⏳ 核心功能单元测试
- ⏳ 端到端集成测试

## 快速开始

### 环境要求
- Python 3.9+
- Node.js 18+
- PostgreSQL 13+

### 🚀 一键启动
```bash
# Windows
start.bat

# Linux/Mac
chmod +x start.sh
./start.sh
```

### 手动启动

#### 后端启动
```bash
cd backend
pip install -r requirements.txt

# 配置数据库
cp .env.example .env
# 编辑 .env 文件配置数据库连接

# 运行数据库迁移
alembic upgrade head

# 启动服务
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

#### 前端启动
```bash
cd frontend
npm install
npm run dev
```

### 访问地址
- 🎨 前端应用: http://localhost:5173
- 🔧 后端 API: http://localhost:8000
- 📋 API 文档: http://localhost:8000/docs

## 功能特色

### 💡 核心创新
1. **文档即数据**: JSON 树结构化表示文档
2. **序列迁移**: 零成本的节点移动和重组
3. **AI 原子能力**: 精准的局部内容增强
4. **上下文感知**: 基于周围内容的智能操作

### 🎯 用户体验
1. **三栏布局**: 文档库 - 编辑器 - AI 助手
2. **实时协作**: 即时保存和内容同步
3. **快捷操作**: 选中文本即可进行 AI 操作
4. **智能整理**: 自动优化文档结构

## 设计理念

本项目基于"文档即数据"的核心理念，将传统的文档编辑升级为基于 AI 的智能内容管理系统。通过 LangGraph 的强大编排能力，实现了高效、精准的局部 AI 操作。