"""
文档解析引擎
将 Markdown/纯文本转换为结构化的 JSON 树
"""

import re
import uuid
from typing import List, Optional, Dict, Any
from models.document import DocumentNode, NodeType, Document
import markdown
from bs4 import BeautifulSoup

class DocumentParser:
    """文档解析器 - 实现文档即数据的核心转换"""
    
    def __init__(self):
        self.md_parser = markdown.Markdown(extensions=[
            'markdown.extensions.extra',
            'markdown.extensions.codehilite',
            'markdown.extensions.toc'
        ])
    
    async def parse_content(self, content: str, doc_type) -> 'ParsedDocument':
        """解析内容为结构化文档
        
        Args:
            content: 要解析的内容
            doc_type: 文档类型 (DocumentType枚举)
            
        Returns:
            ParsedDocument: 解析后的文档
        """
        from models.document import ParsedDocument, DocumentType
        
        if doc_type == DocumentType.MARKDOWN:
            doc = self.parse_markdown(content)
        elif doc_type == DocumentType.PLAIN_TEXT:
            doc = self.parse_plain_text(content)
        else:
            # 默认按纯文本处理
            doc = self.parse_plain_text(content)
        
        return ParsedDocument(
            title=doc.title,
            type=doc_type,
            tree=doc.root,
            word_count=doc.word_count,
            node_count=doc.node_count
        )
    
    def parse_markdown(self, markdown_text: str, title: str = "新文档") -> Document:
        """将 Markdown 文本解析为文档树结构
        
        Args:
            markdown_text: Markdown 格式的文本
            title: 文档标题
            
        Returns:
            Document: 结构化的文档对象
        """
        # 提取标题（如果没有提供）
        if title == "新文档":
            lines = markdown_text.strip().split('\n')
            if lines and lines[0].startswith('# '):
                title = lines[0][2:].strip()
        
        # 转换为 HTML
        html_content = self.md_parser.convert(markdown_text)
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # 创建根节点
        root_node = DocumentNode(
            type=NodeType.ROOT,
            content="",
            children=[]
        )
        
        # 解析 HTML 结构
        current_section = None
        
        for element in soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p', 'ul', 'ol', 'blockquote', 'pre']):
            node = self._parse_html_element(element)
            
            if node.type == NodeType.HEADING:
                # 处理标题层级结构
                if node.level == 1:
                    root_node.children.append(node)
                    current_section = node
                elif node.level == 2 and current_section:
                    current_section.children.append(node)
                else:
                    # 简化处理：其他级别的标题也添加到根节点
                    root_node.children.append(node)
                    if node.level <= 2:
                        current_section = node
            else:
                # 普通内容
                if current_section:
                    current_section.children.append(node)
                else:
                    root_node.children.append(node)
        
        # 创建文档对象
        document = Document(
            title=title,
            root=root_node,
            word_count=self._count_words(root_node),
            node_count=self._count_nodes(root_node)
        )
        
        return document
    
    def parse_plain_text(self, text: str, title: str = "新文档") -> Document:
        """将纯文本解析为文档树结构
        
        Args:
            text: 纯文本内容
            title: 文档标题
            
        Returns:
            Document: 结构化的文档对象
        """
        # 按段落分割
        paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
        
        # 创建根节点
        root_node = DocumentNode(
            type=NodeType.ROOT,
            content="",
            children=[]
        )
        
        current_section = None
        
        for paragraph in paragraphs:
            # 尝试识别标题（基于简单规则）
            if self._is_title_like(paragraph):
                # 创建标题节点
                title_node = DocumentNode(
                    type=NodeType.HEADING,
                    content=paragraph,
                    level=self._detect_title_level(paragraph),
                    children=[]
                )
                root_node.children.append(title_node)
                current_section = title_node
            else:
                # 创建段落节点
                para_node = DocumentNode(
                    type=NodeType.PARAGRAPH,
                    content=paragraph,
                    children=[]
                )
                
                if current_section:
                    current_section.children.append(para_node)
                else:
                    root_node.children.append(para_node)
        
        # 创建文档对象
        document = Document(
            title=title,
            root=root_node,
            word_count=self._count_words(root_node),
            node_count=self._count_nodes(root_node)
        )
        
        return document
    
    def _parse_html_element(self, element) -> DocumentNode:
        """解析单个 HTML 元素为文档节点"""
        tag_name = element.name.lower()
        
        if tag_name.startswith('h'):
            # 标题节点
            level = int(tag_name[1])
            return DocumentNode(
                type=NodeType.HEADING,
                content=element.get_text().strip(),
                level=level,
                children=[]
            )
        elif tag_name == 'p':
            # 段落节点
            return DocumentNode(
                type=NodeType.PARAGRAPH,
                content=element.get_text().strip(),
                children=[]
            )
        elif tag_name in ['ul', 'ol']:
            # 列表节点
            list_node = DocumentNode(
                type=NodeType.LIST,
                content="",
                children=[]
            )
            
            # 解析列表项
            for li in element.find_all('li', recursive=False):
                list_item = DocumentNode(
                    type=NodeType.LIST_ITEM,
                    content=li.get_text().strip(),
                    children=[]
                )
                list_node.children.append(list_item)
            
            return list_node
        elif tag_name == 'blockquote':
            # 引用节点
            return DocumentNode(
                type=NodeType.BLOCKQUOTE,
                content=element.get_text().strip(),
                children=[]
            )
        elif tag_name == 'pre':
            # 代码块节点
            return DocumentNode(
                type=NodeType.CODE_BLOCK,
                content=element.get_text().strip(),
                children=[]
            )
        else:
            # 默认为段落
            return DocumentNode(
                type=NodeType.PARAGRAPH,
                content=element.get_text().strip(),
                children=[]
            )
    
    def _is_title_like(self, text: str) -> bool:
        """判断文本是否像标题"""
        # 简单的标题识别规则
        conditions = [
            len(text) < 100,  # 长度较短
            not text.endswith('.'),  # 不以句号结尾
            not text.endswith('。'),  # 不以中文句号结尾
            len(text.split()) <= 10,  # 单词数不超过10个
            text.strip() != '',  # 非空
        ]
        
        # 如果满足大部分条件，认为是标题
        return sum(conditions) >= 3
    
    def _detect_title_level(self, text: str) -> int:
        """检测标题级别"""
        # 简单的级别检测规则
        if len(text) < 20:
            return 1  # 很短的文本可能是主标题
        elif len(text) < 50:
            return 2  # 中等长度的标题
        else:
            return 3  # 较长的标题
    
    def _count_words(self, node: DocumentNode) -> int:
        """递归计算节点中的字数"""
        word_count = len(node.content.split()) if node.content else 0
        
        for child in node.children:
            word_count += self._count_words(child)
        
        return word_count
    
    def _count_nodes(self, node: DocumentNode) -> int:
        """递归计算节点数量"""
        count = 1  # 当前节点
        
        for child in node.children:
            count += self._count_nodes(child)
        
        return count
    
    def export_to_markdown(self, document: Document) -> str:
        """将文档树导出为 Markdown 格式
        
        Args:
            document: 文档对象
            
        Returns:
            str: Markdown 格式的文本
        """
        return self._node_to_markdown(document.root)
    
    def _node_to_markdown(self, node: DocumentNode, level: int = 0) -> str:
        """递归将节点转换为 Markdown"""
        result = ""
        
        if node.type == NodeType.HEADING:
            prefix = "#" * (node.level or 1)
            result += f"{prefix} {node.content}\n\n"
        elif node.type == NodeType.PARAGRAPH:
            result += f"{node.content}\n\n"
        elif node.type == NodeType.LIST:
            # 列表项由子节点处理
            pass
        elif node.type == NodeType.LIST_ITEM:
            result += f"- {node.content}\n"
        elif node.type == NodeType.BLOCKQUOTE:
            lines = node.content.split('\n')
            quoted_lines = [f"> {line}" for line in lines]
            result += '\n'.join(quoted_lines) + "\n\n"
        elif node.type == NodeType.CODE_BLOCK:
            result += f"```\n{node.content}\n```\n\n"
        
        # 处理子节点
        for child in node.children:
            result += self._node_to_markdown(child, level + 1)
        
        return result

class DocumentEnhancer:
    """文档增强器 - 用 AI 优化解析结果"""
    
    def __init__(self, ai_capabilities):
        self.ai = ai_capabilities
    
    async def enhance_structure(self, document: Document) -> Document:
        """使用 AI 增强文档结构
        
        Args:
            document: 原始文档
            
        Returns:
            Document: 增强后的文档
        """
        # 1. 为没有标题的段落组生成标题
        await self._add_missing_titles(document.root)
        
        # 2. 合并相似的段落
        await self._merge_similar_paragraphs(document.root)
        
        # 3. 更新统计信息
        document.word_count = self._count_words(document.root)
        document.node_count = self._count_nodes(document.root)
        document.version += 1
        
        return document
    
    async def _add_missing_titles(self, node: DocumentNode):
        """为连续的段落组添加标题"""
        if node.type != NodeType.ROOT:
            return
        
        # 查找连续的段落组（没有标题的段落）
        paragraph_groups = []
        current_group = []
        
        for child in node.children:
            if child.type == NodeType.PARAGRAPH:
                current_group.append(child)
            else:
                if len(current_group) >= 2:  # 至少2个段落才考虑添加标题
                    paragraph_groups.append(current_group)
                current_group = []
        
        # 处理最后一组
        if len(current_group) >= 2:
            paragraph_groups.append(current_group)
        
        # 为每组生成标题
        for group in paragraph_groups:
            if len(group) >= 2:
                # 合并前几个段落的内容用于生成标题
                combined_content = " ".join([p.content[:100] for p in group[:3]])
                
                # 调用 AI 生成标题
                try:
                    title = await self.ai.generate_title(
                        content=combined_content,
                        title_level=2,
                        style="descriptive"
                    )
                    
                    # 创建标题节点
                    title_node = DocumentNode(
                        type=NodeType.HEADING,
                        content=title,
                        level=2,
                        children=group,
                        ai_generated=True
                    )
                    
                    # 替换原来的段落组
                    first_index = node.children.index(group[0])
                    
                    # 移除原来的段落
                    for p in group:
                        if p in node.children:
                            node.children.remove(p)
                    
                    # 插入新的标题节点
                    node.children.insert(first_index, title_node)
                    
                except Exception as e:
                    print(f"生成标题失败: {e}")
                    continue
    
    async def _merge_similar_paragraphs(self, node: DocumentNode):
        """合并相似的段落"""
        if not node.children:
            return
        
        i = 0
        while i < len(node.children) - 1:
            current = node.children[i]
            next_node = node.children[i + 1]
            
            if (current.type == NodeType.PARAGRAPH and 
                next_node.type == NodeType.PARAGRAPH and
                len(current.content) < 100 and  # 只合并较短的段落
                len(next_node.content) < 100):
                
                try:
                    # 调用 AI 判断是否应该合并
                    merge_result = await self.ai.merge_check(
                        content1=current.content,
                        content2=next_node.content
                    )
                    
                    if merge_result.get("should_merge", False):
                        # 合并段落
                        current.content = f"{current.content} {next_node.content}"
                        current.metadata["merged"] = True
                        current.metadata["confidence"] = merge_result.get("confidence", 0.5)
                        
                        # 移除下一个节点
                        node.children.pop(i + 1)
                        continue  # 不增加 i，继续检查当前位置
                    
                except Exception as e:
                    print(f"段落合并检查失败: {e}")
            
            # 递归处理子节点
            await self._merge_similar_paragraphs(current)
            
            i += 1
        
        # 处理最后一个节点的子节点
        if node.children:
            await self._merge_similar_paragraphs(node.children[-1])
    
    def _count_words(self, node: DocumentNode) -> int:
        """计算字数"""
        word_count = len(node.content.split()) if node.content else 0
        for child in node.children:
            word_count += self._count_words(child)
        return word_count
    
    def _count_nodes(self, node: DocumentNode) -> int:
        """计算节点数"""
        count = 1
        for child in node.children:
            count += self._count_nodes(child)
        return count