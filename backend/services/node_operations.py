"""
节点操作服务
实现文档树的结构化操作：移动、删除、插入、更新
"""

from typing import Optional, List, Dict, Any
from models.document import Document, DocumentNode, NodeType, OperationLog
import uuid
from datetime import datetime

class NodeOperationService:
    """节点操作服务 - 实现零成本序列迁移"""
    
    def __init__(self):
        pass
    
    def find_node_by_id(self, root: DocumentNode, node_id: str) -> Optional[DocumentNode]:
        """根据 ID 查找节点"""
        if root.id == node_id:
            return root
        
        for child in root.children:
            result = self.find_node_by_id(child, node_id)
            if result:
                return result
        
        return None
    
    def find_parent_node(self, root: DocumentNode, target_id: str) -> Optional[DocumentNode]:
        """查找指定节点的父节点"""
        for child in root.children:
            if child.id == target_id:
                return root
            
            parent = self.find_parent_node(child, target_id)
            if parent:
                return parent
        
        return None
    
    def move_node(
        self, 
        document: Document, 
        source_node_id: str, 
        target_parent_id: str, 
        position: int
    ) -> Document:
        """移动节点到新位置
        
        Args:
            document: 文档对象
            source_node_id: 要移动的节点 ID
            target_parent_id: 目标父节点 ID
            position: 在目标父节点中的位置
            
        Returns:
            Document: 更新后的文档
        """
        # 1. 找到源节点
        source_node = self.find_node_by_id(document.root, source_node_id)
        if not source_node:
            raise ValueError(f"找不到源节点: {source_node_id}")
        
        # 2. 找到源节点的父节点
        source_parent = self.find_parent_node(document.root, source_node_id)
        if not source_parent:
            raise ValueError(f"找不到源节点的父节点: {source_node_id}")
        
        # 3. 找到目标父节点
        if target_parent_id == "root":
            target_parent = document.root
        else:
            target_parent = self.find_node_by_id(document.root, target_parent_id)
            if not target_parent:
                raise ValueError(f"找不到目标父节点: {target_parent_id}")
        
        # 4. 检查是否试图将节点移动到自己的子节点中（避免循环）
        if self._is_ancestor(source_node, target_parent):
            raise ValueError("不能将节点移动到自己的子节点中")
        
        # 5. 从源位置移除
        source_parent.children.remove(source_node)
        
        # 6. 插入到目标位置
        position = max(0, min(position, len(target_parent.children)))
        target_parent.children.insert(position, source_node)
        
        # 7. 记录操作日志
        operation_log = OperationLog(
            operation_type="move_node",
            node_id=source_node_id,
            details={
                "from_parent": source_parent.id,
                "to_parent": target_parent.id,
                "position": position
            }
        )
        document.operation_logs.append(operation_log)
        
        # 8. 更新文档版本和时间
        document.version += 1
        document.updated_at = datetime.utcnow()
        
        return document
    
    def delete_node(self, document: Document, node_id: str) -> Document:
        """删除节点
        
        Args:
            document: 文档对象
            node_id: 要删除的节点 ID
            
        Returns:
            Document: 更新后的文档
        """
        # 不能删除根节点
        if node_id == document.root.id:
            raise ValueError("不能删除根节点")
        
        # 找到目标节点和其父节点
        target_node = self.find_node_by_id(document.root, node_id)
        if not target_node:
            raise ValueError(f"找不到要删除的节点: {node_id}")
        
        parent_node = self.find_parent_node(document.root, node_id)
        if not parent_node:
            raise ValueError(f"找不到父节点: {node_id}")
        
        # 移除节点
        parent_node.children.remove(target_node)
        
        # 记录操作日志
        operation_log = OperationLog(
            operation_type="delete_node",
            node_id=node_id,
            details={
                "parent_id": parent_node.id,
                "node_type": target_node.type,
                "content_preview": target_node.content[:100] if target_node.content else ""
            }
        )
        document.operation_logs.append(operation_log)
        
        # 更新文档
        document.version += 1
        document.updated_at = datetime.utcnow()
        document.node_count = self._count_nodes(document.root)
        document.word_count = self._count_words(document.root)
        
        return document
    
    def insert_node(
        self, 
        document: Document, 
        parent_id: str, 
        position: int, 
        node_type: NodeType, 
        content: str = "",
        metadata: Optional[Dict[str, Any]] = None
    ) -> Document:
        """插入新节点
        
        Args:
            document: 文档对象
            parent_id: 父节点 ID
            position: 插入位置
            node_type: 节点类型
            content: 节点内容
            metadata: 额外的元数据
            
        Returns:
            Document: 更新后的文档
        """
        # 找到父节点
        if parent_id == "root":
            parent_node = document.root
        else:
            parent_node = self.find_node_by_id(document.root, parent_id)
            if not parent_node:
                raise ValueError(f"找不到父节点: {parent_id}")
        
        # 创建新节点
        new_node = DocumentNode(
            type=node_type,
            content=content,
            metadata=metadata or {},
            children=[]
        )
        
        # 设置标题级别（如果是标题节点）
        if node_type == NodeType.HEADING:
            # 根据父节点推断合适的级别
            if parent_node.type == NodeType.ROOT:
                new_node.level = 1
            elif parent_node.type == NodeType.HEADING:
                new_node.level = (parent_node.level or 1) + 1
            else:
                new_node.level = 2
        
        # 插入节点
        position = max(0, min(position, len(parent_node.children)))
        parent_node.children.insert(position, new_node)
        
        # 记录操作日志
        operation_log = OperationLog(
            operation_type="insert_node",
            node_id=new_node.id,
            details={
                "parent_id": parent_node.id,
                "position": position,
                "node_type": node_type,
                "content_preview": content[:100] if content else ""
            }
        )
        document.operation_logs.append(operation_log)
        
        # 更新文档
        document.version += 1
        document.updated_at = datetime.utcnow()
        document.node_count = self._count_nodes(document.root)
        document.word_count = self._count_words(document.root)
        
        return document
    
    def update_node_content(
        self, 
        document: Document, 
        node_id: str, 
        new_content: str,
        metadata_updates: Optional[Dict[str, Any]] = None
    ) -> Document:
        """更新节点内容
        
        Args:
            document: 文档对象
            node_id: 要更新的节点 ID
            new_content: 新内容
            metadata_updates: 元数据更新
            
        Returns:
            Document: 更新后的文档
        """
        # 找到目标节点
        target_node = self.find_node_by_id(document.root, node_id)
        if not target_node:
            raise ValueError(f"找不到要更新的节点: {node_id}")
        
        # 保存旧内容用于日志
        old_content = target_node.content
        
        # 更新内容
        target_node.content = new_content
        
        # 更新元数据
        if metadata_updates:
            target_node.metadata.update(metadata_updates)
        
        # 记录操作日志
        operation_log = OperationLog(
            operation_type="update_content",
            node_id=node_id,
            details={
                "old_content_preview": old_content[:100] if old_content else "",
                "new_content_preview": new_content[:100] if new_content else "",
                "content_length_change": len(new_content) - len(old_content)
            }
        )
        document.operation_logs.append(operation_log)
        
        # 更新文档
        document.version += 1
        document.updated_at = datetime.utcnow()
        document.word_count = self._count_words(document.root)
        
        return document
    
    def duplicate_node(self, document: Document, node_id: str, insert_after: bool = True) -> Document:
        """复制节点
        
        Args:
            document: 文档对象
            node_id: 要复制的节点 ID
            insert_after: 是否插入到原节点后面
            
        Returns:
            Document: 更新后的文档
        """
        # 找到源节点
        source_node = self.find_node_by_id(document.root, node_id)
        if not source_node:
            raise ValueError(f"找不到要复制的节点: {node_id}")
        
        # 找到父节点
        parent_node = self.find_parent_node(document.root, node_id)
        if not parent_node:
            raise ValueError(f"找不到父节点: {node_id}")
        
        # 深度复制节点
        duplicated_node = self._deep_copy_node(source_node)
        
        # 确定插入位置
        original_position = parent_node.children.index(source_node)
        insert_position = original_position + 1 if insert_after else original_position
        
        # 插入复制的节点
        parent_node.children.insert(insert_position, duplicated_node)
        
        # 记录操作日志
        operation_log = OperationLog(
            operation_type="duplicate_node",
            node_id=duplicated_node.id,
            details={
                "source_node_id": source_node.id,
                "parent_id": parent_node.id,
                "position": insert_position
            }
        )
        document.operation_logs.append(operation_log)
        
        # 更新文档
        document.version += 1
        document.updated_at = datetime.utcnow()
        document.node_count = self._count_nodes(document.root)
        document.word_count = self._count_words(document.root)
        
        return document
    
    def get_node_context(self, document: Document, node_id: str, context_size: int = 2) -> Dict[str, Any]:
        """获取节点的上下文信息
        
        Args:
            document: 文档对象
            node_id: 节点 ID
            context_size: 上下文范围（前后节点数量）
            
        Returns:
            Dict: 包含上下文信息的字典
        """
        target_node = self.find_node_by_id(document.root, node_id)
        if not target_node:
            raise ValueError(f"找不到节点: {node_id}")
        
        parent_node = self.find_parent_node(document.root, node_id)
        if not parent_node:
            return {
                "target_node": target_node,
                "parent_node": None,
                "siblings": [],
                "context_before": [],
                "context_after": [],
                "position": -1
            }
        
        # 获取兄弟节点和位置
        siblings = parent_node.children
        position = siblings.index(target_node)
        
        # 获取前后上下文
        context_before = siblings[max(0, position - context_size):position]
        context_after = siblings[position + 1:position + 1 + context_size]
        
        return {
            "target_node": target_node,
            "parent_node": parent_node,
            "siblings": siblings,
            "context_before": context_before,
            "context_after": context_after,
            "position": position,
            "total_siblings": len(siblings)
        }
    
    # 私有辅助方法
    
    def _is_ancestor(self, ancestor: DocumentNode, descendant: DocumentNode) -> bool:
        """检查 ancestor 是否是 descendant 的祖先节点"""
        if ancestor.id == descendant.id:
            return True
        
        for child in ancestor.children:
            if self._is_ancestor(child, descendant):
                return True
        
        return False
    
    def _deep_copy_node(self, node: DocumentNode) -> DocumentNode:
        """深度复制节点"""
        # 创建新节点（会生成新的 ID）
        new_node = DocumentNode(
            type=node.type,
            content=node.content,
            level=node.level,
            metadata=node.metadata.copy(),
            children=[]
        )
        
        # 递归复制子节点
        for child in node.children:
            new_node.children.append(self._deep_copy_node(child))
        
        return new_node
    
    def _count_nodes(self, node: DocumentNode) -> int:
        """递归计算节点数量"""
        count = 1
        for child in node.children:
            count += self._count_nodes(child)
        return count
    
    def _count_words(self, node: DocumentNode) -> int:
        """递归计算字数"""
        word_count = len(node.content.split()) if node.content else 0
        for child in node.children:
            word_count += self._count_words(child)
        return word_count
    
    # 批量操作
    
    def batch_move_nodes(
        self, 
        document: Document, 
        operations: List[Dict[str, Any]]
    ) -> Document:
        """批量移动节点
        
        Args:
            document: 文档对象
            operations: 操作列表，每个操作包含 source_id, target_parent_id, position
            
        Returns:
            Document: 更新后的文档
        """
        for op in operations:
            try:
                document = self.move_node(
                    document=document,
                    source_node_id=op["source_id"],
                    target_parent_id=op["target_parent_id"],
                    position=op["position"]
                )
            except Exception as e:
                # 记录错误但继续处理其他操作
                operation_log = OperationLog(
                    operation_type="batch_move_error",
                    node_id=op.get("source_id", "unknown"),
                    details={
                        "error": str(e),
                        "operation": op
                    }
                )
                document.operation_logs.append(operation_log)
        
        return document
    
    def reorder_children(
        self, 
        document: Document, 
        parent_id: str, 
        new_order: List[str]
    ) -> Document:
        """重新排序子节点
        
        Args:
            document: 文档对象
            parent_id: 父节点 ID
            new_order: 新的子节点 ID 顺序
            
        Returns:
            Document: 更新后的文档
        """
        # 找到父节点
        if parent_id == "root":
            parent_node = document.root
        else:
            parent_node = self.find_node_by_id(document.root, parent_id)
            if not parent_node:
                raise ValueError(f"找不到父节点: {parent_id}")
        
        # 验证所有 ID 都存在
        existing_children = {child.id: child for child in parent_node.children}
        if set(new_order) != set(existing_children.keys()):
            raise ValueError("新顺序与现有子节点不匹配")
        
        # 重新排序
        parent_node.children = [existing_children[child_id] for child_id in new_order]
        
        # 记录操作日志
        operation_log = OperationLog(
            operation_type="reorder_children",
            node_id=parent_id,
            details={
                "new_order": new_order,
                "children_count": len(new_order)
            }
        )
        document.operation_logs.append(operation_log)
        
        # 更新文档
        document.version += 1
        document.updated_at = datetime.utcnow()
        
        return document

class NodeOperations:
    """简化的节点操作类，用于测试"""
    
    def __init__(self):
        self.service = NodeOperationService()
    
    async def find_node(self, root: DocumentNode, node_id: str) -> Optional[DocumentNode]:
        """查找节点"""
        return self.service.find_node_by_id(root, node_id)
    
    async def insert_node(self, root: DocumentNode, target_id: str, new_node: DocumentNode, position: str) -> DocumentNode:
        """插入节点 - 简化版本"""
        # 找到目标节点的父节点
        if position == "after":
            parent = self.service.find_parent_node(root, target_id)
            if parent:
                target_index = None
                for i, child in enumerate(parent.children):
                    if child.id == target_id:
                        target_index = i
                        break
                if target_index is not None:
                    parent.children.insert(target_index + 1, new_node)
        
        return root
    
    async def delete_node(self, root: DocumentNode, node_id: str) -> DocumentNode:
        """删除节点 - 简化版本"""
        parent = self.service.find_parent_node(root, node_id)
        if parent:
            # 找到并移除目标节点
            for child in parent.children[:]:
                if child.id == node_id:
                    parent.children.remove(child)
                    break
        return root
    
    async def move_node(self, root: DocumentNode, source_id: str, target_parent_id: str, position: int) -> DocumentNode:
        """移动节点 - 简化版本"""
        # 找到源节点
        source_node = self.service.find_node_by_id(root, source_id)
        if not source_node:
            return root
        
        # 找到源节点的父节点并移除
        source_parent = self.service.find_parent_node(root, source_id)
        if source_parent:
            source_parent.children.remove(source_node)
        
        # 找到目标父节点并插入
        target_parent = self.service.find_node_by_id(root, target_parent_id)
        if target_parent:
            # 确保position在有效范围内
            position = max(0, min(position, len(target_parent.children)))
            target_parent.children.insert(position, source_node)
        
        return root