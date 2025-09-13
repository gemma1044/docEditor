"""
简化的文档管理 API 接口
仅提供基本的 CRUD 操作用于测试
"""

from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
from datetime import datetime
import uuid

router = APIRouter()

# 临时内存存储
documents_db: Dict[str, Dict[str, Any]] = {}

@router.get("/", response_model=List[Dict[str, Any]])
async def get_documents():
    """获取所有文档列表"""
    return [
        {
            "id": doc_id,
            **doc_data
        }
        for doc_id, doc_data in documents_db.items()
    ]

@router.post("/", response_model=Dict[str, Any])
async def create_document(document: Dict[str, Any]):
    """创建新文档"""
    doc_id = str(uuid.uuid4())
    now = datetime.utcnow().isoformat()
    
    title = document.get("title", "新文档")
    content = document.get("content", "")
    doc_type = document.get("type", "markdown")
    
    document_data = {
        "id": doc_id,
        "title": title,
        "content": content,
        "type": doc_type,
        "tree": {},  # 简化的树结构
        "created_at": now,
        "updated_at": now,
        "author": None,
        "word_count": len(content.split()),
        "node_count": content.count('\n') + 1
    }
    
    documents_db[doc_id] = document_data
    return document_data

@router.get("/{doc_id}", response_model=Dict[str, Any])
async def get_document(doc_id: str):
    """获取单个文档"""
    if doc_id not in documents_db:
        raise HTTPException(status_code=404, detail="文档不存在")
    
    return {
        "id": doc_id,
        **documents_db[doc_id]
    }

@router.put("/{doc_id}", response_model=Dict[str, Any])
async def update_document(doc_id: str, updates: Dict[str, Any]):
    """更新文档"""
    if doc_id not in documents_db:
        raise HTTPException(status_code=404, detail="文档不存在")
    
    document = documents_db[doc_id]
    
    if "title" in updates:
        document["title"] = updates["title"]
    if "content" in updates:
        document["content"] = updates["content"]
        document["word_count"] = len(updates["content"].split())
        document["node_count"] = updates["content"].count('\n') + 1
    
    document["updated_at"] = datetime.utcnow().isoformat()
    documents_db[doc_id] = document
    
    return {
        "id": doc_id,
        **document
    }

@router.delete("/{doc_id}")
async def delete_document(doc_id: str):
    """删除文档"""
    if doc_id not in documents_db:
        raise HTTPException(status_code=404, detail="文档不存在")
    
    del documents_db[doc_id]
    return {"message": "文档删除成功"}

@router.post("/parse", response_model=Dict[str, Any])
async def parse_document(content: str, type: str = "markdown"):
    """解析文档内容"""
    # 简化的解析逻辑
    return {
        "title": content.split('\n')[0].replace('#', '').strip() if content else "无标题",
        "type": type,
        "tree": {"type": "root", "children": []},
        "word_count": len(content.split()),
        "node_count": content.count('\n') + 1
    }

# 健康检查
@router.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "ok", "documents_count": len(documents_db)}