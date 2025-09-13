# AI 文档编辑器 - PostgreSQL 版本

## 迁移说明

现在项目已经从 MongoDB 迁移到 PostgreSQL，具有以下优势：

### 🚀 **PostgreSQL 优势**
- **ACID 事务**: 完整的事务支持，确保数据一致性
- **JSONB 支持**: 原生 JSON 支持，既有结构化又有灵活性
- **全文搜索**: 内置强大的全文搜索功能
- **高性能**: 优秀的查询优化和索引支持
- **扩展性**: 更适合企业级应用

### 📊 **数据库结构**

#### 核心表
- **documents**: 文档主表，JSONB 存储文档树结构
- **operation_logs**: 操作日志表，记录所有文档操作
- **ai_operations**: AI 操作记录表，追踪 AI 处理历史
- **document_versions**: 版本历史表，支持文档版本控制
- **user_sessions**: 用户会话表，支持多用户功能

#### 特性
- **JSONB 字段**: 高效存储和查询 JSON 文档树
- **UUID 主键**: 分布式友好的唯一标识
- **索引优化**: 针对查询模式优化的索引设计
- **外键约束**: 保证数据完整性

### 🛠️ **使用方法**

#### 1. 安装 PostgreSQL
```bash
# Ubuntu/Debian
sudo apt-get install postgresql postgresql-contrib

# macOS
brew install postgresql

# Windows
# 下载官方安装程序
```

#### 2. 创建数据库
```bash
sudo -u postgres psql
CREATE DATABASE ai_doc_editor;
CREATE USER ai_doc_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE ai_doc_editor TO ai_doc_user;
\q
```

#### 3. 配置环境变量
```bash
cp .env.example .env
# 编辑 .env 文件，设置数据库连接信息：
DATABASE_URL=postgresql+asyncpg://ai_doc_user:your_password@localhost/ai_doc_editor
```

#### 4. 运行数据库迁移
```bash
cd backend
pip install -r requirements.txt

# 初始化 Alembic（首次运行）
alembic init alembic

# 创建迁移
alembic revision --autogenerate -m "Initial migration"

# 执行迁移
alembic upgrade head
```

#### 5. 启动应用
```bash
python main.py
```

### 🔧 **开发工具**

#### 数据库管理
```bash
# 查看当前迁移状态
alembic current

# 查看迁移历史
alembic history

# 回滚到指定版本
alembic downgrade <revision>

# 查看 SQL（不执行）
alembic upgrade head --sql
```

#### 性能监控
```sql
-- 查看慢查询
SELECT query, mean_time, calls, total_time 
FROM pg_stat_statements 
ORDER BY total_time DESC 
LIMIT 10;

-- 查看表大小
SELECT 
    schemaname,
    tablename,
    pg_size_pretty(pg_relation_size(schemaname||'.'||tablename)) as size
FROM pg_tables 
WHERE schemaname = 'public'
ORDER BY pg_relation_size(schemaname||'.'||tablename) DESC;
```

### 📈 **性能优化**

#### JSON 查询优化
```sql
-- 为 JSONB 字段创建 GIN 索引
CREATE INDEX idx_documents_content_gin ON documents USING gin(content);

-- 为常用查询路径创建索引
CREATE INDEX idx_documents_title ON documents USING gin(to_tsvector('english', title));
```

#### 连接池优化
```python
# 在 settings.py 中调整连接池参数
database_pool_size: int = 20
database_max_overflow: int = 30
```

### 🔒 **安全配置**

#### 数据库安全
```sql
-- 创建只读用户
CREATE USER ai_doc_readonly WITH PASSWORD 'readonly_password';
GRANT CONNECT ON DATABASE ai_doc_editor TO ai_doc_readonly;
GRANT USAGE ON SCHEMA public TO ai_doc_readonly;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO ai_doc_readonly;
```

#### 连接安全
```bash
# 使用 SSL 连接
DATABASE_URL=postgresql+asyncpg://user:pass@localhost/db?ssl=require
```

### 🚀 **部署建议**

#### 生产环境
- 使用连接池（如 PgBouncer）
- 配置主从复制
- 定期备份数据库
- 监控查询性能
- 使用 SSL 加密连接

#### Docker 部署
```yaml
version: '3.8'
services:
  postgres:
    image: postgres:15
    environment:
      POSTGRES_DB: ai_doc_editor
      POSTGRES_USER: ai_doc_user
      POSTGRES_PASSWORD: your_password
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

volumes:
  postgres_data:
```

现在您的 AI 文档编辑器已经升级为使用 PostgreSQL，享受更强大的数据管理能力！