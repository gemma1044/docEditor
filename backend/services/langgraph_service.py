"""
LangGraph 工作流服务
编排文档处理、AI 增强和结构化操作的状态图
"""

from typing import Dict, List, Optional, Annotated, Any
from typing_extensions import TypedDict
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command

from models.document import Document, DocumentNode, NodeType, AIOperationRequest, AIOperationResponse
from services.ai_capabilities import get_ai_tools
from services.document_parser import DocumentParser, DocumentEnhancer
from services.node_operations import NodeOperationService

class DocumentWorkflowState(TypedDict):
    """文档工作流状态"""
    # 核心数据
    document: Optional[Document]
    
    # 操作相关
    current_operation: Optional[str]
    target_node_id: Optional[str]
    operation_context: Dict[str, Any]
    
    # AI 交互
    messages: Annotated[List[BaseMessage], add_messages]
    ai_operation_history: List[AIOperationRequest]
    
    # 结果和状态
    operation_result: Optional[Dict[str, Any]]
    error_message: Optional[str]
    processing_complete: bool

class DocumentWorkflowService:
    """基于 LangGraph 的文档工作流服务"""
    
    def __init__(self, llm_model):
        self.llm = llm_model
        self.parser = DocumentParser()
        self.enhancer = DocumentEnhancer(None)  # 稍后初始化
        self.node_ops = NodeOperationService()
        
        # 获取 AI 工具
        self.ai_tools = get_ai_tools(llm_model)
        self.tool_node = ToolNode(self.ai_tools)
        
        # 创建工作流图
        self.workflow = self._create_workflow()
        self.app = self.workflow.compile(checkpointer=MemorySaver())
    
    def _create_workflow(self) -> StateGraph:
        """创建文档处理工作流"""
        
        # 定义状态图
        workflow = StateGraph(DocumentWorkflowState)
        
        # 添加节点
        workflow.add_node("parse_document", self._parse_document_node)
        workflow.add_node("analyze_intent", self._analyze_intent_node)
        workflow.add_node("ai_tools", self.tool_node)
        workflow.add_node("execute_operation", self._execute_operation_node)
        workflow.add_node("enhance_structure", self._enhance_structure_node)
        workflow.add_node("finalize_result", self._finalize_result_node)
        
        # 定义流程
        workflow.add_edge(START, "parse_document")
        workflow.add_edge("parse_document", "analyze_intent")
        
        # 根据意图分支
        workflow.add_conditional_edges(
            "analyze_intent",
            self._route_by_intent,
        )
        
        # AI 工具执行后的路由
        workflow.add_conditional_edges(
            "ai_tools",
            self._after_ai_tools,
        )
        
        workflow.add_edge("execute_operation", "finalize_result")
        workflow.add_edge("enhance_structure", "finalize_result")
        workflow.add_edge("finalize_result", END)
        
        return workflow
    
    # 节点实现
    
    def _parse_document_node(self, state: DocumentWorkflowState) -> Dict[str, Any]:
        """文档解析节点"""
        try:
            # 如果已有文档，跳过解析
            if state.get("document"):
                return {"processing_complete": False}
            
            # 从消息中提取文档内容
            messages = state.get("messages", [])
            if not messages:
                return {"error_message": "没有找到文档内容"}
            
            # 获取最新的用户消息
            user_message = None
            for msg in reversed(messages):
                if isinstance(msg, HumanMessage):
                    user_message = msg
                    break
            
            if not user_message:
                return {"error_message": "没有找到用户输入"}
            
            content = user_message.content
            
            # 判断内容类型并解析
            if content.startswith("# ") or "## " in content or "### " in content:
                # Markdown 格式
                document = self.parser.parse_markdown(content, "导入文档")
            else:
                # 纯文本格式
                document = self.parser.parse_plain_text(content, "导入文档")
            
            return {
                "document": document,
                "processing_complete": False,
                "messages": [AIMessage(content=f"文档解析完成，共 {document.node_count} 个节点，{document.word_count} 个单词")]
            }
            
        except Exception as e:
            return {"error_message": f"文档解析失败: {str(e)}"}
    
    def _analyze_intent_node(self, state: DocumentWorkflowState) -> Dict[str, Any]:
        """意图分析节点"""
        messages = state.get("messages", [])
        
        # 获取最新的用户消息
        latest_user_msg = None
        for msg in reversed(messages):
            if isinstance(msg, HumanMessage):
                latest_user_msg = msg.content
                break
        
        if not latest_user_msg:
            return {"current_operation": "parse_only"}
        
        # 简单的意图识别（实际项目中可以使用更复杂的 NLU）
        content_lower = latest_user_msg.lower()
        
        if any(keyword in content_lower for keyword in ["扩写", "expand", "详细", "丰富"]):
            return {"current_operation": "expand_content"}
        elif any(keyword in content_lower for keyword in ["总结", "summarize", "摘要"]):
            return {"current_operation": "summarize_content"}
        elif any(keyword in content_lower for keyword in ["精炼", "refine", "简化", "优化"]):
            return {"current_operation": "refine_content"}
        elif any(keyword in content_lower for keyword in ["标题", "title", "章节"]):
            return {"current_operation": "generate_title"}
        elif any(keyword in content_lower for keyword in ["整理", "结构", "优化"]):
            return {"current_operation": "enhance_structure"}
        elif any(keyword in content_lower for keyword in ["移动", "move", "调整"]):
            return {"current_operation": "move_node"}
        else:
            # 默认进行结构增强
            return {"current_operation": "enhance_structure"}
    
    def _execute_operation_node(self, state: DocumentWorkflowState) -> Dict[str, Any]:
        """执行结构化操作节点"""
        operation = state.get("current_operation")
        document = state.get("document")
        
        if not document:
            return {"error_message": "没有文档可操作"}
        
        try:
            if operation == "move_node":
                # 处理节点移动操作
                # 这里需要从上下文中提取移动的具体参数
                result = self.node_ops.move_node(
                    document=document,
                    source_node_id=state.get("target_node_id", ""),
                    target_parent_id="root",
                    position=0
                )
                return {
                    "document": result,
                    "operation_result": {"success": True, "operation": "move_node"},
                    "messages": [AIMessage(content="节点移动完成")]
                }
            else:
                # 其他操作将由 AI 工具处理
                return {"processing_complete": False}
                
        except Exception as e:
            return {"error_message": f"操作执行失败: {str(e)}"}
    
    def _enhance_structure_node(self, state: DocumentWorkflowState) -> Dict[str, Any]:
        """结构增强节点"""
        document = state.get("document")
        
        if not document:
            return {"error_message": "没有文档可增强"}
        
        try:
            # 使用增强器改进文档结构
            enhanced_doc = self.enhancer.enhance_structure(document)
            
            return {
                "document": enhanced_doc,
                "operation_result": {"success": True, "operation": "enhance_structure"},
                "messages": [AIMessage(content="文档结构优化完成")]
            }
            
        except Exception as e:
            return {"error_message": f"结构增强失败: {str(e)}"}
    
    def _finalize_result_node(self, state: DocumentWorkflowState) -> Dict[str, Any]:
        """结果整理节点"""
        document = state.get("document")
        operation_result = state.get("operation_result", {})
        error_message = state.get("error_message")
        
        if error_message:
            return {
                "processing_complete": True,
                "messages": [AIMessage(content=f"处理失败: {error_message}")]
            }
        
        if document:
            # 更新文档统计
            document.word_count = self._count_words(document.root)
            document.node_count = self._count_nodes(document.root)
            
            success_msg = "文档处理完成"
            if operation_result.get("operation"):
                success_msg += f"，执行了 {operation_result['operation']} 操作"
            
            return {
                "document": document,
                "processing_complete": True,
                "messages": [AIMessage(content=success_msg)]
            }
        
        return {
            "processing_complete": True,
            "messages": [AIMessage(content="处理完成")]
        }
    
    # 路由函数
    
    def _route_by_intent(self, state: DocumentWorkflowState) -> str:
        """根据意图路由"""
        operation = state.get("current_operation", "enhance_structure")
        
        # AI 工具操作
        if operation in ["expand_content", "summarize_content", "refine_content", "generate_title"]:
            return "ai_tools"
        # 结构操作
        elif operation == "enhance_structure":
            return "enhance_structure"
        # 节点操作
        elif operation in ["move_node", "delete_node", "insert_node"]:
            return "execute_operation"
        else:
            return "enhance_structure"
    
    def _after_ai_tools(self, state: DocumentWorkflowState) -> str:
        """AI 工具执行后的路由"""
        # 检查是否有错误
        if state.get("error_message"):
            return "finalize_result"
        
        # 通常 AI 工具执行后直接完成
        return "finalize_result"
    
    # 工具函数
    
    def _count_words(self, node: DocumentNode) -> int:
        """计算节点字数"""
        count = len(node.content.split()) if node.content else 0
        for child in node.children:
            count += self._count_words(child)
        return count
    
    def _count_nodes(self, node: DocumentNode) -> int:
        """计算节点数量"""
        count = 1
        for child in node.children:
            count += self._count_nodes(child)
        return count
    
    # 公共接口
    
    async def process_document(
        self, 
        content: str, 
        operation: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """处理文档的主要入口"""
        
        # 构建初始状态
        initial_state = {
            "document": None,
            "current_operation": operation,
            "operation_context": context or {},
            "messages": [HumanMessage(content=content)],
            "ai_operation_history": [],
            "operation_result": None,
            "error_message": None,
            "processing_complete": False
        }
        
        # 执行工作流
        config = {"configurable": {"thread_id": "main"}}
        
        try:
            final_state = None
            async for state in self.app.astream(initial_state, config):
                final_state = state
            
            # 提取结果
            result = {
                "success": not final_state.get("error_message"),
                "document": final_state.get("document"),
                "messages": final_state.get("messages", []),
                "operation_result": final_state.get("operation_result"),
                "error": final_state.get("error_message")
            }
            
            return result
            
        except Exception as e:
            return {
                "success": False,
                "error": f"工作流执行失败: {str(e)}",
                "document": None,
                "messages": []
            }
    
    async def process_ai_operation(
        self,
        document: Document,
        operation_request: AIOperationRequest
    ) -> AIOperationResponse:
        """处理单个 AI 操作"""
        
        # 构建操作特定的状态
        initial_state = {
            "document": document,
            "current_operation": operation_request.operation,
            "target_node_id": operation_request.node_id,
            "operation_context": {
                "context_nodes": operation_request.context_nodes,
                "instruction": operation_request.instruction,
                "options": operation_request.options
            },
            "messages": [HumanMessage(content=operation_request.instruction or f"执行 {operation_request.operation} 操作")],
            "ai_operation_history": [operation_request],
            "operation_result": None,
            "error_message": None,
            "processing_complete": False
        }
        
        config = {"configurable": {"thread_id": f"op_{operation_request.node_id}"}}
        
        try:
            final_state = None
            async for state in self.app.astream(initial_state, config):
                final_state = state
            
            # 构建响应
            if final_state.get("error_message"):
                return AIOperationResponse(
                    success=False,
                    result_content="",
                    confidence_score=0.0,
                    tokens_used=0,
                    operation_id=operation_request.node_id,
                    suggested_actions=[]
                )
            
            # 从消息中提取 AI 响应
            ai_content = ""
            messages = final_state.get("messages", [])
            for msg in reversed(messages):
                if isinstance(msg, AIMessage):
                    ai_content = msg.content
                    break
            
            return AIOperationResponse(
                success=True,
                result_content=ai_content,
                confidence_score=0.8,  # 默认置信度
                tokens_used=100,  # 估算值
                operation_id=operation_request.node_id,
                suggested_actions=[]
            )
            
        except Exception as e:
            return AIOperationResponse(
                success=False,
                result_content=f"操作失败: {str(e)}",
                confidence_score=0.0,
                tokens_used=0,
                operation_id=operation_request.node_id,
                suggested_actions=[]
            )