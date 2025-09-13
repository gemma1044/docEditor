"""
AI 文档编辑器 - 后端服务
简化版本用于前后端联调测试
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# 导入 API 路由
from api.documents import router as documents_router
from api.ai_operations import router as ai_operations_router

# 创建 FastAPI 应用
app = FastAPI(
    title="AI 文档编辑器 API",
    description="基于 LangGraph 的智能文档编辑器后端服务",
    version="1.0.0"
)

# 配置 CORS - 使用更灵活的配置适应 Replit 环境
import os
import re

# 动态获取允许的源
allowed_origins = [
    "http://localhost:5000", 
    "http://127.0.0.1:5000", 
    "http://localhost:5173", 
    "http://localhost:5174", 
    "http://127.0.0.1:5173", 
    "http://127.0.0.1:5174"
]

# 添加 Replit 域名
replit_domain = os.getenv("REPLIT_DEV_DOMAIN")
if replit_domain:
    allowed_origins.extend([
        f"https://{replit_domain}",
        f"http://{replit_domain}"
    ])

app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"^https://.*\.pike\.replit\.dev$",
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(documents_router, prefix="/api/documents", tags=["documents"])
app.include_router(ai_operations_router, prefix="/api/ai", tags=["ai"])

@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "AI 文档编辑器 API",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/api/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "service": "ai-doc-editor-backend",
        "version": "1.0.0"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)