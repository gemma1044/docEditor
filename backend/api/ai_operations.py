"""
AI 操作 API
提供基于 DeepSeek 的 AI 功能
"""

from fastapi import APIRouter, HTTPException
from typing import Dict, Any, List, Optional
from pydantic import BaseModel
from datetime import datetime
import logging

from services.ai_service import ai_service

logger = logging.getLogger(__name__)

router = APIRouter()

class AIOperationRequest(BaseModel):
    """AI 操作请求"""
    operation: str  # expand, summarize, refine, generate_title
    content: str
    context: Optional[str] = ""
    instruction: Optional[str] = ""
    options: Optional[Dict[str, Any]] = {}

class ChatRequest(BaseModel):
    """聊天请求"""
    message: str
    document_content: str
    chat_history: Optional[List[Dict]] = []

@router.post("/{doc_id}/operate", response_model=Dict[str, Any])
async def perform_ai_operation(doc_id: str, request: AIOperationRequest):
    """执行 AI 操作"""
    
    if not ai_service.is_available():
        raise HTTPException(status_code=503, detail="AI 服务不可用，请检查 API 密钥配置")
    
    try:
        if request.operation == "expand":
            result = await ai_service.expand_content(request.content, request.context, request.instruction)
        elif request.operation == "summarize":
            result = await ai_service.summarize_content(request.content, request.context, request.instruction)
        elif request.operation == "refine":
            result = await ai_service.refine_content(request.content, request.context, request.instruction)
        elif request.operation == "generate_title":
            result = await ai_service.generate_title(request.content, request.context, request.instruction)
        else:
            raise HTTPException(status_code=400, detail=f"不支持的操作类型: {request.operation}")
        
        return result
        
    except Exception as e:
        logger.error(f"AI operation failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{doc_id}/chat", response_model=Dict[str, Any])
async def chat_with_document(doc_id: str, request: ChatRequest):
    """与文档对话"""
    
    if not ai_service.is_available():
        raise HTTPException(status_code=503, detail="AI 服务不可用，请检查 API 密钥配置")
    
    try:
        result = await ai_service.chat_with_document(
            request.message, 
            request.document_content, 
            request.chat_history
        )
        return result
        
    except Exception as e:
        logger.error(f"Document chat failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{doc_id}/history")
async def get_operation_history(doc_id: str):
    """获取 AI 操作历史"""
    return {
        "document_id": doc_id,
        "operations": [
            {
                "id": "op-1",
                "operation": "expand",
                "timestamp": datetime.utcnow().isoformat(),
                "status": "completed"
            }
        ]
    }

@router.post("/{doc_id}/batch")
async def batch_operations(doc_id: str, operations: list):
    """批量 AI 操作"""
    results = []
    for op in operations:
        # 模拟批量处理
        results.append({
            "success": True,
            "operation": op.get("operation", "unknown"),
            "result_content": f"批量处理结果: {op.get('operation', 'unknown')}"
        })
    
    return results