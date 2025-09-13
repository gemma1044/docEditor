"""
AI 服务模块 - 支持 DeepSeek API
基于 OpenAI 兼容接口实现
"""

import os
import json
import logging
from typing import Dict, Any, Optional, List
from pydantic import BaseModel
from openai import OpenAI

logger = logging.getLogger(__name__)

class AIOperationRequest(BaseModel):
    """AI 操作请求"""
    operation: str  # expand, summarize, refine, generate_title
    node_id: str
    context_nodes: Optional[List[str]] = []
    instruction: Optional[str] = ""
    options: Optional[Dict[str, Any]] = {}

class AIOperationResponse(BaseModel):
    """AI 操作响应"""
    success: bool
    result_content: str
    confidence_score: float
    tokens_used: int
    operation_id: str
    suggested_actions: List[str]

class AIService:
    """AI 服务类 - 支持 DeepSeek API"""
    
    def __init__(self):
        # 使用 DeepSeek API
        self.deepseek_api_key = os.getenv("DEEPSEEK_API_KEY")
        if not self.deepseek_api_key:
            logger.warning("DEEPSEEK_API_KEY not found, AI features will be disabled")
            self.client = None
        else:
            # DeepSeek 使用 OpenAI 兼容接口
            self.client = OpenAI(
                api_key=self.deepseek_api_key,
                base_url="https://api.deepseek.com/v1"
            )
            logger.info("DeepSeek AI service initialized successfully")
    
    def is_available(self) -> bool:
        """检查 AI 服务是否可用"""
        return self.client is not None
    
    async def expand_content(self, content: str, context: str = "", instruction: str = "") -> Dict[str, Any]:
        """扩写内容"""
        if not self.is_available():
            raise Exception("AI service not available - missing API key")
        
        prompt = f"""请扩写以下内容，使其更加详细和丰富：

原始内容：
{content}

{f"上下文：{context}" if context else ""}
{f"特殊要求：{instruction}" if instruction else ""}

请提供扩写后的内容，保持原有的语言风格和主题。"""

        try:
            response = self.client.chat.completions.create(
                model="deepseek-chat",  # DeepSeek 模型名称
                messages=[
                    {"role": "system", "content": "你是一个专业的文档编辑助手，擅长扩写和丰富文本内容。"},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1000,
                temperature=0.7
            )
            
            result_content = response.choices[0].message.content
            tokens_used = response.usage.total_tokens if response.usage else 0
            
            return {
                "success": True,
                "result_content": result_content,
                "confidence_score": 0.85,
                "tokens_used": tokens_used,
                "operation_id": f"expand_{hash(content)}",
                "suggested_actions": ["应用扩写", "继续优化", "重新生成"]
            }
            
        except Exception as e:
            logger.error(f"Content expansion failed: {str(e)}")
            raise Exception(f"扩写失败: {str(e)}")
    
    async def summarize_content(self, content: str, context: str = "", instruction: str = "") -> Dict[str, Any]:
        """总结内容"""
        if not self.is_available():
            raise Exception("AI service not available - missing API key")
        
        prompt = f"""请总结以下内容的要点：

原始内容：
{content}

{f"上下文：{context}" if context else ""}
{f"特殊要求：{instruction}" if instruction else ""}

请提供简洁的总结，突出关键信息和主要观点。"""

        try:
            response = self.client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system", "content": "你是一个专业的文档编辑助手，擅长总结和提炼文本要点。"},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.3
            )
            
            result_content = response.choices[0].message.content
            tokens_used = response.usage.total_tokens if response.usage else 0
            
            return {
                "success": True,
                "result_content": result_content,
                "confidence_score": 0.9,
                "tokens_used": tokens_used,
                "operation_id": f"summarize_{hash(content)}",
                "suggested_actions": ["应用总结", "进一步压缩", "重新总结"]
            }
            
        except Exception as e:
            logger.error(f"Content summarization failed: {str(e)}")
            raise Exception(f"总结失败: {str(e)}")
    
    async def refine_content(self, content: str, context: str = "", instruction: str = "") -> Dict[str, Any]:
        """润色内容"""
        if not self.is_available():
            raise Exception("AI service not available - missing API key")
        
        prompt = f"""请润色以下内容，改善语言表达和文章质量：

原始内容：
{content}

{f"上下文：{context}" if context else ""}
{f"特殊要求：{instruction}" if instruction else ""}

请提供润色后的内容，保持原意的同时提升表达效果。"""

        try:
            response = self.client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system", "content": "你是一个专业的文档编辑助手，擅长润色和优化文本表达。"},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=800,
                temperature=0.5
            )
            
            result_content = response.choices[0].message.content
            tokens_used = response.usage.total_tokens if response.usage else 0
            
            return {
                "success": True,
                "result_content": result_content,
                "confidence_score": 0.88,
                "tokens_used": tokens_used,
                "operation_id": f"refine_{hash(content)}",
                "suggested_actions": ["应用润色", "进一步优化", "重新润色"]
            }
            
        except Exception as e:
            logger.error(f"Content refinement failed: {str(e)}")
            raise Exception(f"润色失败: {str(e)}")
    
    async def generate_title(self, content: str, context: str = "", instruction: str = "") -> Dict[str, Any]:
        """生成标题"""
        if not self.is_available():
            raise Exception("AI service not available - missing API key")
        
        prompt = f"""请为以下内容生成合适的标题：

内容：
{content}

{f"上下文：{context}" if context else ""}
{f"特殊要求：{instruction}" if instruction else ""}

请提供3-5个不同风格的标题选项，简洁有力且能准确概括内容。"""

        try:
            response = self.client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system", "content": "你是一个专业的文档编辑助手，擅长创作吸引人的标题。"},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=300,
                temperature=0.8
            )
            
            result_content = response.choices[0].message.content
            tokens_used = response.usage.total_tokens if response.usage else 0
            
            return {
                "success": True,
                "result_content": result_content,
                "confidence_score": 0.85,
                "tokens_used": tokens_used,
                "operation_id": f"title_{hash(content)}",
                "suggested_actions": ["选择标题", "生成更多选项", "自定义标题"]
            }
            
        except Exception as e:
            logger.error(f"Title generation failed: {str(e)}")
            raise Exception(f"标题生成失败: {str(e)}")
    
    async def chat_with_document(self, message: str, document_content: str, chat_history: List[Dict] = []) -> Dict[str, Any]:
        """与文档对话"""
        if not self.is_available():
            raise Exception("AI service not available - missing API key")
        
        # 构建对话历史
        messages = [
            {"role": "system", "content": f"""你是一个AI文档助手，帮助用户理解和编辑文档。

当前文档内容：
{document_content[:2000]}{"..." if len(document_content) > 2000 else ""}

请基于文档内容回答用户问题，提供有用的建议和帮助。"""}
        ]
        
        # 添加历史对话，转换前端格式到OpenAI格式
        for chat in chat_history[-10:]:  # 最多保留最近10轮对话
            if chat.get("type") == "user":
                messages.append({"role": "user", "content": chat.get("message", "")})
            elif chat.get("type") == "assistant":
                messages.append({"role": "assistant", "content": chat.get("message", "")})
        
        # 添加当前问题
        messages.append({"role": "user", "content": message})
        
        try:
            response = self.client.chat.completions.create(
                model="deepseek-chat",
                messages=messages,
                max_tokens=800,
                temperature=0.7
            )
            
            result_content = response.choices[0].message.content
            tokens_used = response.usage.total_tokens if response.usage else 0
            
            return {
                "success": True,
                "result_content": result_content,
                "confidence_score": 0.9,
                "tokens_used": tokens_used,
                "operation_id": f"chat_{hash(message)}",
                "suggested_actions": ["继续对话", "应用建议", "查看更多"]
            }
            
        except Exception as e:
            logger.error(f"Document chat failed: {str(e)}")
            raise Exception(f"对话失败: {str(e)}")

# 全局 AI 服务实例
ai_service = AIService()