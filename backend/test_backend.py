#!/usr/bin/env python3
"""
AI文档编辑器后端功能验证脚本
测试所有核心功能：文档CRUD、AI操作、数据库连接等
"""

import asyncio
import json
import sys
import os
from typing import Dict, Any
import traceback

# 添加当前目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import get_database, init_database
from services.database_service import DatabaseService
from services.document_parser import DocumentParser
from services.ai_capabilities import AICapabilities
from services.node_operations import NodeOperations
from models.document import DocumentCreate, DocumentNode, DocumentType


class BackendValidator:
    """后端功能验证器"""
    
    def __init__(self):
        self.db_service = None
        self.parser = DocumentParser()
        self.ai_capabilities = AICapabilities()
        self.node_ops = NodeOperations()
        self.test_results = []
    
    async def setup(self):
        """初始化测试环境"""
        try:
            # 初始化数据库
            await init_database()
            db = await get_database()
            self.db_service = DatabaseService(db)
            print("✓ 数据库连接成功")
            return True
        except Exception as e:
            print(f"✗ 数据库连接失败: {e}")
            return False
    
    def log_test(self, test_name: str, success: bool, message: str = ""):
        """记录测试结果"""
        status = "✓" if success else "✗"
        result = f"{status} {test_name}"
        if message:
            result += f": {message}"
        print(result)
        self.test_results.append({
            "test": test_name,
            "success": success,
            "message": message
        })
    
    async def test_document_parser(self):
        """测试文档解析器"""
        try:
            # 测试Markdown解析
            markdown_content = """# 标题1
这是第一段内容。

## 子标题
这是第二段内容。

- 列表项1
- 列表项2
"""
            
            parsed = await self.parser.parse_content(markdown_content, DocumentType.MARKDOWN)
            
            # 验证解析结果
            assert parsed.title == "标题1"
            assert parsed.type == DocumentType.MARKDOWN
            assert len(parsed.tree.children) >= 2
            
            self.log_test("文档解析器 - Markdown", True)
            
            # 测试纯文本解析
            text_content = "这是一段纯文本内容。\n\n这是第二段。"
            parsed_text = await self.parser.parse_content(text_content, DocumentType.PLAIN_TEXT)
            
            assert parsed_text.type == DocumentType.PLAIN_TEXT
            self.log_test("文档解析器 - 纯文本", True)
            
        except Exception as e:
            self.log_test("文档解析器", False, str(e))
    
    async def test_database_operations(self):
        """测试数据库操作"""
        try:
            # 创建测试文档
            test_doc = DocumentCreate(
                title="测试文档",
                content="# 测试内容\n这是一个测试文档。",
                type=DocumentType.MARKDOWN
            )
            
            # 测试创建文档
            created_doc = await self.db_service.create_document(test_doc)
            assert created_doc.id is not None
            assert created_doc.title == "测试文档"
            self.log_test("数据库操作 - 创建文档", True)
            
            # 测试获取文档
            retrieved_doc = await self.db_service.get_document(created_doc.id)
            assert retrieved_doc is not None
            assert retrieved_doc.title == "测试文档"
            self.log_test("数据库操作 - 获取文档", True)
            
            # 测试更新文档
            retrieved_doc.title = "更新后的标题"
            updated_doc = await self.db_service.update_document(retrieved_doc.id, retrieved_doc)
            assert updated_doc.title == "更新后的标题"
            self.log_test("数据库操作 - 更新文档", True)
            
            # 测试列出文档
            docs = await self.db_service.list_documents()
            assert len(docs) >= 1
            self.log_test("数据库操作 - 列出文档", True)
            
            # 测试删除文档
            deleted = await self.db_service.delete_document(created_doc.id)
            assert deleted is True
            self.log_test("数据库操作 - 删除文档", True)
            
        except Exception as e:
            self.log_test("数据库操作", False, str(e))
    
    async def test_ai_capabilities(self):
        """测试AI功能"""
        try:
            # 测试内容总结
            test_content = "这是一段很长的内容，需要总结。人工智能技术在现代社会中发挥着越来越重要的作用，从自动驾驶到智能助手，AI正在改变我们的生活方式。"
            
            summary = await self.ai_capabilities.summarize_content(test_content)
            assert isinstance(summary, str)
            assert len(summary) > 0
            self.log_test("AI功能 - 内容总结", True, f"总结长度: {len(summary)}")
            
            # 测试内容扩写
            short_content = "AI很重要。"
            expanded = await self.ai_capabilities.expand_content(short_content)
            assert isinstance(expanded, str)
            assert len(expanded) > len(short_content)
            self.log_test("AI功能 - 内容扩写", True, f"扩写后长度: {len(expanded)}")
            
            # 测试内容润色
            rough_content = "这个文档写的不好，需要改进。"
            refined = await self.ai_capabilities.refine_content(rough_content)
            assert isinstance(refined, str)
            assert len(refined) > 0
            self.log_test("AI功能 - 内容润色", True)
            
            # 测试标题生成
            content_for_title = "本文档介绍了人工智能在教育领域的应用，包括个性化学习、智能评估等方面。"
            title = await self.ai_capabilities.generate_title(content_for_title)
            assert isinstance(title, str)
            assert len(title) > 0
            self.log_test("AI功能 - 标题生成", True, f"生成标题: {title}")
            
        except Exception as e:
            self.log_test("AI功能", False, str(e))
    
    async def test_node_operations(self):
        """测试节点操作"""
        try:
            # 创建测试节点
            root = DocumentNode(
                id="root",
                type="root",
                content="",
                children=[
                    DocumentNode(id="1", type="heading", content="标题1", level=1),
                    DocumentNode(id="2", type="paragraph", content="段落1"),
                    DocumentNode(id="3", type="paragraph", content="段落2")
                ]
            )
            
            # 测试移动节点
            moved_tree = await self.node_ops.move_node(root, "2", "1", 0)
            assert moved_tree.children[0].id == "1"
            assert moved_tree.children[0].children[0].id == "2"
            self.log_test("节点操作 - 移动节点", True)
            
            # 测试插入节点
            new_node = DocumentNode(id="4", type="paragraph", content="新段落")
            inserted_tree = await self.node_ops.insert_node(root, "3", new_node, "after")
            
            # 查找节点3的位置
            node_3_index = None
            for i, child in enumerate(inserted_tree.children):
                if child.id == "3":
                    node_3_index = i
                    break
            
            assert node_3_index is not None
            assert inserted_tree.children[node_3_index + 1].id == "4"
            self.log_test("节点操作 - 插入节点", True)
            
            # 测试删除节点
            deleted_tree = await self.node_ops.delete_node(root, "2")
            node_ids = [child.id for child in deleted_tree.children]
            assert "2" not in node_ids
            self.log_test("节点操作 - 删除节点", True)
            
        except Exception as e:
            self.log_test("节点操作", False, str(e))
    
    async def test_integration(self):
        """测试集成功能"""
        try:
            # 创建完整的文档处理流程
            content = """# AI文档编辑器
这是一个基于LangGraph的AI文档编辑器。

## 主要功能
- 文档解析
- AI增强
- 结构化编辑
"""
            
            # 1. 解析文档
            parsed_doc = await self.parser.parse_content(content, DocumentType.MARKDOWN)
            assert parsed_doc.title == "AI文档编辑器"
            
            # 2. 保存到数据库
            doc_create = DocumentCreate(
                title=parsed_doc.title,
                content=content,
                type=parsed_doc.type,
                tree=parsed_doc.tree.model_dump()
            )
            
            saved_doc = await self.db_service.create_document(doc_create)
            assert saved_doc.id is not None
            
            # 3. AI增强内容
            enhanced_title = await self.ai_capabilities.generate_title(content)
            assert isinstance(enhanced_title, str)
            
            # 4. 更新文档
            saved_doc.title = enhanced_title
            updated_doc = await self.db_service.update_document(saved_doc.id, saved_doc)
            assert updated_doc.title == enhanced_title
            
            # 5. 清理
            await self.db_service.delete_document(saved_doc.id)
            
            self.log_test("集成测试", True, "完整流程测试通过")
            
        except Exception as e:
            self.log_test("集成测试", False, str(e))
    
    async def run_all_tests(self):
        """运行所有测试"""
        print("=== AI文档编辑器后端功能验证 ===\n")
        
        # 初始化
        if not await self.setup():
            return False
        
        # 运行测试
        await self.test_document_parser()
        await self.test_database_operations()
        await self.test_ai_capabilities()
        await self.test_node_operations()
        await self.test_integration()
        
        # 统计结果
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results if result["success"])
        failed_tests = total_tests - passed_tests
        
        print(f"\n=== 测试结果统计 ===")
        print(f"总测试数: {total_tests}")
        print(f"通过: {passed_tests}")
        print(f"失败: {failed_tests}")
        print(f"成功率: {passed_tests/total_tests*100:.1f}%")
        
        if failed_tests > 0:
            print("\n失败的测试:")
            for result in self.test_results:
                if not result["success"]:
                    print(f"  - {result['test']}: {result['message']}")
        
        return failed_tests == 0


async def main():
    """主函数"""
    validator = BackendValidator()
    success = await validator.run_all_tests()
    
    if success:
        print("\n🎉 所有测试通过！后端功能验证成功。")
        sys.exit(0)
    else:
        print("\n❌ 部分测试失败，请检查错误信息。")
        sys.exit(1)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n测试被用户中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n测试执行出错: {e}")
        traceback.print_exc()
        sys.exit(1)