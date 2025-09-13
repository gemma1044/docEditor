"""
配置管理
"""

from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional, List
import os

class Settings(BaseSettings):
    """应用配置"""
    
    # 基础配置
    app_name: str = "AI 文档编辑器"
    debug: bool = False
    
    # API 配置
    host: str = "0.0.0.0"
    port: int = 8000
    cors_origins: List[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]
    
    # 数据库配置
    database_url: str = Field(default="postgresql+asyncpg://postgres:password@localhost/ai_doc_editor", env="DATABASE_URL")
    database_echo: bool = False  # 是否输出 SQL 日志
    database_pool_size: int = 10
    database_max_overflow: int = 20
    
    # AI 服务配置
    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    default_llm_provider: str = "openai"  # openai, anthropic
    default_model: str = "gpt-4"
    
    # LangGraph 配置
    langgraph_max_iterations: int = 10
    langgraph_timeout: int = 300  # 5 分钟
    
    # 文档处理配置
    max_document_size: int = 10 * 1024 * 1024  # 10MB
    max_nodes_per_document: int = 10000
    ai_context_window: int = 4000
    
    # 缓存配置
    redis_url: Optional[str] = None
    cache_ttl: int = 3600  # 1小时
    
    # 安全配置
    secret_key: str = "your-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # 日志配置
    log_level: str = "INFO"
    log_file: Optional[str] = None
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

# 全局设置实例
_settings = None

def get_settings() -> Settings:
    """获取设置实例"""
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings