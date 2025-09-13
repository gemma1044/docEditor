#!/usr/bin/env python3
"""
简化的后端验证脚本
测试核心组件而不需要完整的数据库环境
"""

import asyncio
import json
import sys
import os
from typing import Dict, Any

# 添加当前目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def test_imports():
    """测试所有模块导入"""
    try:
        # 测试模型导入
        from models.document import DocumentCreate, DocumentNode, DocumentType
        print("✓ 文档模型导入成功")
        
        # 测试服务导入
        from services.document_parser import DocumentParser
        print("✓ 文档解析器导入成功")
        
        from services.ai_capabilities import AICapabilities
        print("✓ AI功能模块导入成功")
        
        from services.node_operations import NodeOperations
        print("✓ 节点操作模块导入成功")
        
        # 测试配置导入
        from config.settings import Settings
        print("✓ 配置模块导入成功")
        
        return True
    except Exception as e:
        print(f"✗ 模块导入失败: {e}")
        return False


def test_models():
    """测试数据模型"""
    try:
        from models.document import DocumentCreate, DocumentNode, DocumentType
        
        # 测试DocumentNode创建
        node = DocumentNode(
            id="test1",
            type="paragraph",
            content="测试内容"
        )
        assert node.id == "test1"
        assert node.type == "paragraph"
        assert node.content == "测试内容"
        print("✓ DocumentNode模型测试通过")
        
        # 测试嵌套节点
        parent = DocumentNode(
            id="parent",
            type="root",
            content="",
            children=[node]
        )
        assert len(parent.children) == 1
        assert parent.children[0].id == "test1"
        print("✓ 嵌套节点模型测试通过")
        
        # 测试DocumentCreate
        doc_create = DocumentCreate(
            title="测试文档",
            content="# 测试\n内容",
            type=DocumentType.MARKDOWN
        )
        assert doc_create.title == "测试文档"
        assert doc_create.type == DocumentType.MARKDOWN
        print("✓ DocumentCreate模型测试通过")
        
        return True
    except Exception as e:
        print(f"✗ 模型测试失败: {e}")
        return False


async def test_document_parser():
    """测试文档解析器"""
    try:
        from services.document_parser import DocumentParser
        from models.document import DocumentType
        
        parser = DocumentParser()
        
        # 测试Markdown解析
        markdown = """# 主标题
这是第一段。

## 子标题
这是第二段。

- 项目1
- 项目2
"""
        
        result = await parser.parse_content(markdown, DocumentType.MARKDOWN)
        assert result.title == "主标题"
        assert result.type == DocumentType.MARKDOWN
        assert result.tree is not None
        print("✓ Markdown解析测试通过")
        
        # 测试纯文本解析
        text = "这是纯文本内容。\n\n第二段内容。"
        result_text = await parser.parse_content(text, DocumentType.PLAIN_TEXT)
        assert result_text.type == DocumentType.PLAIN_TEXT
        print("✓ 纯文本解析测试通过")
        
        return True
    except Exception as e:
        print(f"✗ 文档解析器测试失败: {e}")
        return False


async def test_node_operations():
    """测试节点操作"""
    try:
        from services.node_operations import NodeOperations
        from models.document import DocumentNode
        
        node_ops = NodeOperations()
        
        # 创建测试树
        root = DocumentNode(
            id="root",
            type="root",
            content="",
            children=[
                DocumentNode(id="1", type="heading", content="标题1"),
                DocumentNode(id="2", type="paragraph", content="段落1"),
                DocumentNode(id="3", type="paragraph", content="段落2")
            ]
        )
        
        # 测试查找节点
        found = await node_ops.find_node(root, "2")
        assert found is not None
        assert found.id == "2"
        print("✓ 节点查找测试通过")
        
        # 测试插入节点
        new_node = DocumentNode(id="4", type="paragraph", content="新段落")
        updated_tree = await node_ops.insert_node(root, "2", new_node, "after")
        
        # 验证插入结果
        node_ids = [child.id for child in updated_tree.children]
        assert "4" in node_ids
        print("✓ 节点插入测试通过")
        
        # 测试删除节点
        deleted_tree = await node_ops.delete_node(root, "3")
        remaining_ids = [child.id for child in deleted_tree.children]
        assert "3" not in remaining_ids
        print("✓ 节点删除测试通过")
        
        return True
    except Exception as e:
        print(f"✗ 节点操作测试失败: {e}")
        return False


def test_json_serialization():
    """测试JSON序列化"""
    try:
        from models.document import DocumentNode
        
        # 创建复杂的文档树
        doc_tree = DocumentNode(
            id="root",
            type="root",
            content="",
            children=[
                DocumentNode(
                    id="h1",
                    type="heading",
                    content="主标题",
                    level=1,
                    children=[
                        DocumentNode(id="p1", type="paragraph", content="段落1"),
                        DocumentNode(
                            id="h2",
                            type="heading", 
                            content="子标题",
                            level=2,
                            children=[
                                DocumentNode(id="p2", type="paragraph", content="段落2")
                            ]
                        )
                    ]
                )
            ]
        )
        
        # 测试序列化
        serialized = doc_tree.model_dump()
        assert isinstance(serialized, dict)
        assert serialized["id"] == "root"
        assert len(serialized["children"]) == 1
        print("✓ JSON序列化测试通过")
        
        # 测试反序列化
        deserialized = DocumentNode.model_validate(serialized)
        assert deserialized.id == "root"
        assert len(deserialized.children) == 1
        assert deserialized.children[0].children[1].children[0].content == "段落2"
        print("✓ JSON反序列化测试通过")
        
        return True
    except Exception as e:
        print(f"✗ JSON序列化测试失败: {e}")
        return False


def test_configuration():
    """测试配置系统"""
    try:
        from config.settings import Settings
        
        settings = Settings()
        
        # 验证基本配置
        assert hasattr(settings, 'database_url')
        assert hasattr(settings, 'openai_api_key')
        assert hasattr(settings, 'cors_origins')
        assert settings.app_name == "AI 文档编辑器"
        assert settings.database_url.startswith("postgresql")
        print("✓ 配置系统测试通过")
        
        return True
    except Exception as e:
        print(f"✗ 配置系统测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


async def run_validation():
    """运行所有验证测试"""
    print("=== AI文档编辑器后端验证 ===\n")
    
    tests = [
        ("模块导入", test_imports),
        ("数据模型", test_models),
        ("文档解析器", test_document_parser),
        ("节点操作", test_node_operations),
        ("JSON序列化", test_json_serialization),
        ("配置系统", test_configuration)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n--- 测试: {test_name} ---")
        try:
            if asyncio.iscoroutinefunction(test_func):
                result = await test_func()
            else:
                result = test_func()
            
            if result:
                passed += 1
                print(f"✓ {test_name} 通过")
            else:
                print(f"✗ {test_name} 失败")
        except Exception as e:
            print(f"✗ {test_name} 执行出错: {e}")
    
    print(f"\n=== 验证结果 ===")
    print(f"总测试数: {total}")
    print(f"通过: {passed}")
    print(f"失败: {total - passed}")
    print(f"成功率: {passed/total*100:.1f}%")
    
    if passed == total:
        print("\n🎉 所有验证通过！后端核心功能正常。")
        return True
    else:
        print(f"\n❌ {total - passed} 个测试失败，请检查相关组件。")
        return False


if __name__ == "__main__":
    try:
        success = asyncio.run(run_validation())
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n验证被用户中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n验证执行出错: {e}")
        sys.exit(1)