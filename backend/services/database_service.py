"""
文档数据库服务
"""

from typing import List, Optional, Dict, Any
from sqlalchemy import select, update, delete
from sqlalchemy.orm import selectinload
from datetime import datetime
import json

from database import get_async_session
from models.database_models import DocumentModel, OperationLogModel, AIOperationModel
from models.document import Document, DocumentNode, OperationLog
from services.document_parser import DocumentParser

class DocumentDatabaseService:
    """文档数据库服务"""
    
    def __init__(self):
        self.parser = DocumentParser()
    
    async def create_document(self, document: Document) -> str:
        """创建新文档"""
        async with get_async_session() as session:
            # 将 Pydantic 模型转换为数据库模型
            db_document = DocumentModel(
                doc_id=document.doc_id,
                title=document.title,
                author=document.author,
                content=self._serialize_document_tree(document.root),
                word_count=document.word_count,
                node_count=document.node_count,
                version=document.version,
                ai_context_window=document.ai_context_window
            )
            
            session.add(db_document)
            await session.commit()
            
            return document.doc_id
    
    async def get_document(self, doc_id: str) -> Optional[Document]:
        """根据 ID 获取文档"""
        async with get_async_session() as session:
            # 查询文档，包含操作日志
            stmt = select(DocumentModel).options(
                selectinload(DocumentModel.operations)
            ).where(DocumentModel.doc_id == doc_id)
            
            result = await session.execute(stmt)
            db_document = result.scalar_one_or_none()
            
            if not db_document:
                return None
            
            # 转换为 Pydantic 模型
            return self._convert_to_pydantic(db_document)
    
    async def list_documents(self, offset: int = 0, limit: int = 100) -> List[Dict[str, Any]]:
        """获取文档列表"""
        async with get_async_session() as session:
            stmt = select(DocumentModel).offset(offset).limit(limit).order_by(DocumentModel.updated_at.desc())
            result = await session.execute(stmt)
            db_documents = result.scalars().all()
            
            documents = []
            for db_doc in db_documents:
                documents.append({
                    "doc_id": db_doc.doc_id,
                    "title": db_doc.title,
                    "author": db_doc.author,
                    "word_count": db_doc.word_count,
                    "node_count": db_doc.node_count,
                    "version": db_doc.version,
                    "created_at": db_doc.created_at,
                    "updated_at": db_doc.updated_at
                })
            
            return documents
    
    async def update_document(self, doc_id: str, document: Document) -> bool:
        """更新文档"""
        async with get_async_session() as session:
            stmt = update(DocumentModel).where(
                DocumentModel.doc_id == doc_id
            ).values(
                title=document.title,
                content=self._serialize_document_tree(document.root),
                word_count=document.word_count,
                node_count=document.node_count,
                version=document.version,
                updated_at=datetime.utcnow()
            )
            
            result = await session.execute(stmt)
            return result.rowcount > 0
    
    async def delete_document(self, doc_id: str) -> bool:
        """删除文档"""
        async with get_async_session() as session:
            stmt = delete(DocumentModel).where(DocumentModel.doc_id == doc_id)
            result = await session.execute(stmt)
            return result.rowcount > 0
    
    async def add_operation_log(self, doc_id: str, operation_log: OperationLog) -> bool:
        """添加操作日志"""
        async with get_async_session() as session:
            # 先获取文档的数据库 ID
            doc_stmt = select(DocumentModel.id).where(DocumentModel.doc_id == doc_id)
            doc_result = await session.execute(doc_stmt)
            document_id = doc_result.scalar_one_or_none()
            
            if not document_id:
                return False
            
            db_log = OperationLogModel(
                document_id=document_id,
                operation_type=operation_log.operation_type,
                node_id=operation_log.node_id,
                details=operation_log.details,
                timestamp=operation_log.timestamp,
                user_id=operation_log.user_id
            )
            
            session.add(db_log)
            await session.commit()
            return True
    
    async def get_document_history(self, doc_id: str) -> List[Dict[str, Any]]:
        """获取文档操作历史"""
        async with get_async_session() as session:
            stmt = select(OperationLogModel).join(DocumentModel).where(
                DocumentModel.doc_id == doc_id
            ).order_by(OperationLogModel.timestamp.desc())
            
            result = await session.execute(stmt)
            db_logs = result.scalars().all()
            
            history = []
            for db_log in db_logs:
                history.append({
                    "id": str(db_log.id),
                    "operation_type": db_log.operation_type,
                    "node_id": db_log.node_id,
                    "details": db_log.details,
                    "timestamp": db_log.timestamp,
                    "user_id": db_log.user_id
                })
            
            return history
    
    async def search_documents(self, query: str) -> List[Dict[str, Any]]:
        """搜索文档"""
        async with get_async_session() as session:
            # 使用 PostgreSQL 的全文搜索
            stmt = select(DocumentModel).where(
                DocumentModel.title.ilike(f"%{query}%")
            ).order_by(DocumentModel.updated_at.desc())
            
            result = await session.execute(stmt)
            db_documents = result.scalars().all()
            
            documents = []
            for db_doc in db_documents:
                documents.append({
                    "doc_id": db_doc.doc_id,
                    "title": db_doc.title,
                    "author": db_doc.author,
                    "word_count": db_doc.word_count,
                    "node_count": db_doc.node_count,
                    "version": db_doc.version,
                    "created_at": db_doc.created_at,
                    "updated_at": db_doc.updated_at
                })
            
            return documents
    
    async def get_document_statistics(self) -> Dict[str, Any]:
        """获取文档统计信息"""
        async with get_async_session() as session:
            from sqlalchemy import func
            
            # 统计总文档数
            total_docs_stmt = select(func.count(DocumentModel.id))
            total_docs_result = await session.execute(total_docs_stmt)
            total_docs = total_docs_result.scalar()
            
            # 统计总操作数
            total_ops_stmt = select(func.count(OperationLogModel.id))
            total_ops_result = await session.execute(total_ops_stmt)
            total_ops = total_ops_result.scalar()
            
            # 统计总字数
            total_words_stmt = select(func.sum(DocumentModel.word_count))
            total_words_result = await session.execute(total_words_stmt)
            total_words = total_words_result.scalar() or 0
            
            return {
                "total_documents": total_docs,
                "total_operations": total_ops,
                "total_words": total_words,
                "average_words_per_doc": total_words / total_docs if total_docs > 0 else 0
            }
    
    # 私有方法
    
    def _serialize_document_tree(self, node: DocumentNode) -> Dict[str, Any]:
        """将文档树序列化为 JSON"""
        return json.loads(node.model_dump_json())
    
    def _deserialize_document_tree(self, data: Dict[str, Any]) -> DocumentNode:
        """从 JSON 反序列化文档树"""
        return DocumentNode.model_validate(data)
    
    def _convert_to_pydantic(self, db_document: DocumentModel) -> Document:
        """将数据库模型转换为 Pydantic 模型"""
        # 反序列化文档树
        root_node = self._deserialize_document_tree(db_document.content)
        
        # 转换操作日志
        operation_logs = []
        for db_log in db_document.operations:
            operation_logs.append(OperationLog(
                id=str(db_log.id),
                operation_type=db_log.operation_type,
                node_id=db_log.node_id,
                details=db_log.details or {},
                timestamp=db_log.timestamp,
                user_id=db_log.user_id
            ))
        
        return Document(
            doc_id=db_document.doc_id,
            title=db_document.title,
            root=root_node,
            created_at=db_document.created_at,
            updated_at=db_document.updated_at,
            version=db_document.version,
            author=db_document.author,
            word_count=db_document.word_count,
            node_count=db_document.node_count,
            operation_logs=operation_logs,
            ai_context_window=db_document.ai_context_window
        )