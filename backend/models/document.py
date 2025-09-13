"""
文档数据模型定义
实现 PRD 中"文档即数据"的核心理念
"""

from datetime import datetime
from typing import Dict, List, Optional, Union, Any
from pydantic import BaseModel, Field
import uuid
from enum import Enum

class NodeType(str, Enum):
    """节点类型枚举"""
    ROOT = "root"
    HEADING = "heading"
    PARAGRAPH = "paragraph"
    LIST = "list"
    LIST_ITEM = "list_item"
    BLOCKQUOTE = "blockquote"
    CODE_BLOCK = "code_block"
    DIVIDER = "divider"

class DocumentNode(BaseModel):
    """文档节点 - JSON 树的基本单元"""
    id: str = Field(default_factory=lambda: f"node-{uuid.uuid4().hex[:8]}")
    type: NodeType
    content: str = ""
    level: Optional[int] = None  # 标题级别 (1-6)
    children: List['DocumentNode'] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    # AI 操作相关字段
    last_ai_operation: Optional[str] = None  # 最后执行的 AI 操作
    ai_generated: bool = False  # 是否为 AI 生成内容
    confidence_score: Optional[float] = None  # AI 生成内容的置信度
    
    class Config:
        use_enum_values = True

class OperationLog(BaseModel):
    """操作日志 - 记录文档的所有变更"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    operation_type: str  # "move", "edit", "ai_expand", "ai_refine", etc.
    node_id: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    details: Dict[str, Any] = Field(default_factory=dict)
    user_id: Optional[str] = None

class Document(BaseModel):
    """完整的文档模型"""
    doc_id: str = Field(default_factory=lambda: f"doc-{uuid.uuid4().hex}")
    title: str
    root: DocumentNode
    
    # 元数据
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    version: int = 1
    author: Optional[str] = None
    
    # 文档统计
    word_count: int = 0
    node_count: int = 0
    
    # 操作历史
    operation_logs: List[OperationLog] = Field(default_factory=list)
    
    # AI 相关配置
    ai_context_window: int = 4000  # AI 操作的上下文窗口大小
    
    class Config:
        use_enum_values = True

class NodeOperation(BaseModel):
    """节点操作请求模型"""
    operation: str  # "move", "delete", "insert", "update"
    source_node_id: str
    target_node_id: Optional[str] = None
    position: Optional[int] = None  # 插入位置
    content: Optional[str] = None  # 新内容
    metadata: Dict[str, Any] = Field(default_factory=dict)

class AIOperationRequest(BaseModel):
    """AI 操作请求模型"""
    operation: str  # "expand", "summarize", "refine", "generate_title"
    node_id: str
    context_nodes: List[str] = Field(default_factory=list)  # 上下文节点ID
    instruction: Optional[str] = None  # 自定义指令
    options: Dict[str, Any] = Field(default_factory=dict)

class AIOperationResponse(BaseModel):
    """AI 操作响应模型"""
    success: bool
    result_content: str
    confidence_score: float
    tokens_used: int
    operation_id: str
    suggested_actions: List[str] = Field(default_factory=list)

class DocumentType(str, Enum):
    """文档类型枚举"""
    MARKDOWN = "markdown"
    PLAIN_TEXT = "plain_text"
    HTML = "html"

class DocumentCreate(BaseModel):
    """创建文档请求模型"""
    title: str
    content: str
    type: DocumentType = DocumentType.MARKDOWN
    tree: Optional[Dict[str, Any]] = None
    author: Optional[str] = None

class DocumentUpdate(BaseModel):
    """更新文档请求模型"""
    title: Optional[str] = None
    content: Optional[str] = None
    tree: Optional[Dict[str, Any]] = None

class DocumentResponse(BaseModel):
    """文档响应模型"""
    id: str
    title: str
    content: str
    type: DocumentType
    tree: Dict[str, Any]
    created_at: datetime
    updated_at: datetime
    author: Optional[str] = None
    word_count: int
    node_count: int

class ParsedDocument(BaseModel):
    """解析后的文档模型"""
    title: str
    type: DocumentType
    tree: DocumentNode
    word_count: int = 0
    node_count: int = 0

# 更新前向引用
DocumentNode.model_rebuild()