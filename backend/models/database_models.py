"""
SQLAlchemy 数据库模型
"""

from sqlalchemy import Column, String, Text, Integer, DateTime, Boolean, JSON, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

from database import Base

class DocumentModel(Base):
    """文档表模型"""
    __tablename__ = "documents"
    
    # 主键
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    doc_id = Column(String(50), unique=True, index=True, nullable=False)
    
    # 基本信息
    title = Column(String(500), nullable=False)
    author = Column(String(100), nullable=True)
    
    # 文档内容 (JSON 树结构)
    content = Column(JSONB, nullable=False)  # 存储 DocumentNode 树
    
    # 统计信息
    word_count = Column(Integer, default=0)
    node_count = Column(Integer, default=0)
    version = Column(Integer, default=1)
    
    # 时间戳
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # AI 配置
    ai_context_window = Column(Integer, default=4000)
    
    # 关系
    operations = relationship("OperationLogModel", back_populates="document", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Document(doc_id={self.doc_id}, title={self.title})>"

class OperationLogModel(Base):
    """操作日志表模型"""
    __tablename__ = "operation_logs"
    
    # 主键
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # 关联文档
    document_id = Column(UUID(as_uuid=True), ForeignKey("documents.id"), nullable=False)
    
    # 操作信息
    operation_type = Column(String(50), nullable=False)  # move, edit, ai_expand, etc.
    node_id = Column(String(50), nullable=False)  # 目标节点 ID
    
    # 操作详情 (JSON)
    details = Column(JSONB, nullable=True)
    
    # 时间戳
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # 用户信息
    user_id = Column(String(100), nullable=True)
    
    # 关系
    document = relationship("DocumentModel", back_populates="operations")
    
    def __repr__(self):
        return f"<OperationLog(operation_type={self.operation_type}, node_id={self.node_id})>"

class AIOperationModel(Base):
    """AI 操作记录表"""
    __tablename__ = "ai_operations"
    
    # 主键
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # 关联文档
    document_id = Column(UUID(as_uuid=True), ForeignKey("documents.id"), nullable=False)
    
    # 操作信息
    operation_type = Column(String(50), nullable=False)  # expand, summarize, refine, etc.
    node_id = Column(String(50), nullable=False)
    
    # 请求和响应
    request_data = Column(JSONB, nullable=False)  # AIOperationRequest 数据
    response_data = Column(JSONB, nullable=True)  # AIOperationResponse 数据
    
    # 执行状态
    status = Column(String(20), default="pending")  # pending, processing, completed, failed
    error_message = Column(Text, nullable=True)
    
    # AI 相关信息
    model_used = Column(String(50), nullable=True)
    tokens_used = Column(Integer, default=0)
    confidence_score = Column(Integer, nullable=True)  # 存储为整数 (0-100)
    
    # 时间戳
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    completed_at = Column(DateTime, nullable=True)
    
    def __repr__(self):
        return f"<AIOperation(operation_type={self.operation_type}, status={self.status})>"

class DocumentVersionModel(Base):
    """文档版本历史表"""
    __tablename__ = "document_versions"
    
    # 主键
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # 关联文档
    document_id = Column(UUID(as_uuid=True), ForeignKey("documents.id"), nullable=False)
    
    # 版本信息
    version_number = Column(Integer, nullable=False)
    content_snapshot = Column(JSONB, nullable=False)  # 该版本的完整内容
    
    # 变更信息
    change_summary = Column(String(500), nullable=True)
    changed_by = Column(String(100), nullable=True)
    
    # 时间戳
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    def __repr__(self):
        return f"<DocumentVersion(version={self.version_number})>"

class UserSessionModel(Base):
    """用户会话表 (用于多用户支持)"""
    __tablename__ = "user_sessions"
    
    # 主键
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # 用户信息
    user_id = Column(String(100), nullable=False, index=True)
    session_token = Column(String(255), unique=True, nullable=False)
    
    # 会话数据
    session_data = Column(JSONB, nullable=True)  # 存储用户偏好、上下文等
    
    # 状态
    is_active = Column(Boolean, default=True)
    
    # 时间戳
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    last_accessed = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    expires_at = Column(DateTime, nullable=True)
    
    def __repr__(self):
        return f"<UserSession(user_id={self.user_id}, is_active={self.is_active})>"