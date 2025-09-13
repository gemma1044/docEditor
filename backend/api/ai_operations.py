"""
简化的 AI 操作 API
提供模拟的 AI 功能用于测试
"""

from fastapi import APIRouter, HTTPException
from typing import Dict, Any
from datetime import datetime

router = APIRouter()

@router.post("/{doc_id}/operate", response_model=Dict[str, Any])
async def perform_ai_operation(doc_id: str, request: Dict[str, Any]):
    """执行 AI 操作"""
    
    operation = request.get("operation")
    node_id = request.get("node_id", "root")
    instruction = request.get("instruction")
    
    # 模拟 AI 操作结果
    mock_results = {
        "expand": "这是扩写后的内容，增加了更多细节和说明，使得原文更加丰富和完整。",
        "summarize": "这是总结后的内容，提炼了核心要点。",
        "refine": "这是润色后的内容，语言更加优雅流畅。",
        "generate_title": "AI 生成的标题"
    }
    
    if operation not in mock_results:
        raise HTTPException(status_code=400, detail=f"不支持的操作类型: {operation}")
    
    return {
        "success": True,
        "result_content": mock_results[operation],
        "confidence_score": 0.85,
        "tokens_used": 150,
        "operation_id": f"op-{doc_id}-{operation}",
        "suggested_actions": ["apply", "discard", "modify"]
    }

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