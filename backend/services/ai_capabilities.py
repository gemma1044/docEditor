"""
AI 原子能力定义
基于 LangGraph ToolNode 实现文档的各种 AI 增强功能
"""

from typing import Dict, List, Optional, Annotated
from langchain_core.tools import tool
from langgraph.prebuilt import InjectedState
import json
import re

class AIAtomicCapabilities:
    """AI 原子能力集合"""
    
    def __init__(self, llm_model):
        self.llm = llm_model
    
    @tool
    def summarize_content(
        self, 
        content: str, 
        max_length: int = 100,
        state: Annotated[dict, InjectedState] = None
    ) -> str:
        """总结一段文本内容
        
        Args:
            content: 要总结的文本内容
            max_length: 总结的最大长度
            state: 图状态，包含文档上下文
            
        Returns:
            总结后的文本
        """
        prompt = f"""
        请对以下文本进行总结，要求：
        1. 保持核心信息不丢失
        2. 语言简洁明了
        3. 总结长度不超过 {max_length} 字
        
        原文：
        {content}
        
        总结：
        """
        
        response = self.llm.invoke(prompt)
        return response.content.strip()
    
    @tool
    def expand_content(
        self, 
        content: str,
        context_before: str = "",
        context_after: str = "",
        expansion_type: str = "detailed",
        state: Annotated[dict, InjectedState] = None
    ) -> str:
        """扩写一段文本内容
        
        Args:
            content: 要扩写的文本内容
            context_before: 前文上下文
            context_after: 后文上下文
            expansion_type: 扩写类型 (detailed, example, explanation)
            state: 图状态，包含文档上下文
            
        Returns:
            扩写后的文本
        """
        expansion_instructions = {
            "detailed": "请详细阐述这段内容，增加更多细节和说明",
            "example": "请为这段内容添加具体的例子和案例",
            "explanation": "请对这段内容进行更深入的解释和分析"
        }
        
        instruction = expansion_instructions.get(expansion_type, expansion_instructions["detailed"])
        
        prompt = f"""
        {instruction}
        
        上下文：
        前文：{context_before}
        
        需要扩写的内容：
        {content}
        
        后文：{context_after}
        
        扩写要求：
        1. 保持与上下文的连贯性
        2. 语言风格与原文一致
        3. 内容丰富但不偏离主题
        
        扩写结果：
        """
        
        response = self.llm.invoke(prompt)
        return response.content.strip()
    
    @tool
    def refine_content(
        self, 
        content: str,
        refinement_type: str = "clarity",
        state: Annotated[dict, InjectedState] = None
    ) -> str:
        """精炼和优化文本内容
        
        Args:
            content: 要精炼的文本内容
            refinement_type: 精炼类型 (clarity, conciseness, professionalism)
            state: 图状态
            
        Returns:
            精炼后的文本
        """
        refinement_instructions = {
            "clarity": "提高文本的清晰度，使表达更准确明了",
            "conciseness": "精简文本，删除冗余和无关信息",
            "professionalism": "提升文本的专业性和正式程度"
        }
        
        instruction = refinement_instructions.get(refinement_type, refinement_instructions["clarity"])
        
        prompt = f"""
        请对以下文本进行精炼优化，目标是{instruction}。
        
        原文：
        {content}
        
        优化要求：
        1. 保持原意不变
        2. 删除口语化和冗余表达
        3. 使用更准确和专业的表达
        
        精炼后的文本：
        """
        
        response = self.llm.invoke(prompt)
        return response.content.strip()
    
    @tool
    def generate_title(
        self, 
        content: str,
        title_level: int = 2,
        style: str = "descriptive",
        state: Annotated[dict, InjectedState] = None
    ) -> str:
        """为内容生成标题
        
        Args:
            content: 要生成标题的内容
            title_level: 标题级别 (1-6)
            style: 标题风格 (descriptive, question, summary)
            state: 图状态
            
        Returns:
            生成的标题
        """
        style_instructions = {
            "descriptive": "生成描述性标题，概括内容要点",
            "question": "生成问题式标题，引发思考",
            "summary": "生成总结性标题，提炼核心观点"
        }
        
        instruction = style_instructions.get(style, style_instructions["descriptive"])
        
        prompt = f"""
        请为以下内容生成一个 H{title_level} 级别的标题。
        
        要求：{instruction}
        
        内容：
        {content}
        
        标题要求：
        1. 简洁有力，不超过 20 字
        2. 准确反映内容主题
        3. 适合作为 H{title_level} 标题的语调
        
        生成的标题：
        """
        
        response = self.llm.invoke(prompt)
        return response.content.strip()
    
    @tool
    def merge_check(
        self, 
        content1: str,
        content2: str,
        threshold: float = 0.7,
        state: Annotated[dict, InjectedState] = None
    ) -> Dict[str, any]:
        """检查两段内容是否适合合并
        
        Args:
            content1: 第一段内容
            content2: 第二段内容
            threshold: 相似度阈值
            state: 图状态
            
        Returns:
            合并检查结果
        """
        prompt = f"""
        请分析以下两段内容是否在讨论同一主题，是否适合合并成一个段落。
        
        段落1：
        {content1}
        
        段落2：
        {content2}
        
        请从以下几个维度分析：
        1. 主题相关性 (0-1)
        2. 逻辑连贯性 (0-1)
        3. 内容重复度 (0-1)
        4. 是否建议合并 (true/false)
        5. 合并理由或不合并理由
        
        请以 JSON 格式返回结果：
        {{"relatedness": 0.8, "coherence": 0.9, "overlap": 0.3, "should_merge": true, "reason": "两段内容都在讨论同一技术概念，逻辑连贯"}}
        """
        
        response = self.llm.invoke(prompt)
        try:
            result = json.loads(response.content.strip())
            result["confidence"] = (result["relatedness"] + result["coherence"]) / 2
            return result
        except json.JSONDecodeError:
            # 如果解析失败，返回默认结果
            return {
                "relatedness": 0.5,
                "coherence": 0.5,
                "overlap": 0.0,
                "should_merge": False,
                "reason": "无法准确分析",
                "confidence": 0.5
            }

# 导出所有原子能力的工具列表
def get_ai_tools(llm_model):
    """获取所有 AI 原子能力工具"""
    capabilities = AIAtomicCapabilities(llm_model)
    
    return [
        capabilities.summarize_content,
        capabilities.expand_content,
        capabilities.refine_content,
        capabilities.generate_title,
        capabilities.merge_check,
    ]

class AICapabilities:
    """AI功能的简化接口类，用于测试和简单调用"""
    
    def __init__(self):
        # 模拟LLM响应，仅用于测试
        pass
    
    async def summarize_content(self, content: str) -> str:
        """总结内容"""
        # 简单的总结逻辑，仅用于测试
        words = content.split()
        if len(words) <= 10:
            return content
        return " ".join(words[:10]) + "..."
    
    async def expand_content(self, content: str) -> str:
        """扩写内容"""
        return f"{content} 这是扩写的内容部分，增加了更多细节和说明。"
    
    async def refine_content(self, content: str) -> str:
        """精炼内容"""
        return content.replace("很", "").replace("非常", "").strip()
    
    async def generate_title(self, content: str) -> str:
        """生成标题"""
        words = content.split()[:5]
        return "关于" + " ".join(words) + "的说明"