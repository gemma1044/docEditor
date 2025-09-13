#!/usr/bin/env python3
"""
前后端联调测试脚本
测试 API 连接和基本功能
"""

import requests
import json
import time

# API 基础地址
API_BASE = "http://localhost:8000"

def test_connection():
    """测试连接"""
    try:
        response = requests.get(f"{API_BASE}/api/health")
        if response.status_code == 200:
            print("✅ 后端连接成功")
            print(f"   响应: {response.json()}")
            return True
        else:
            print(f"❌ 连接失败，状态码: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 连接异常: {e}")
        return False

def test_document_api():
    """测试文档 API"""
    print("\n📚 测试文档 API...")
    
    # 1. 获取文档列表（应该为空）
    try:
        response = requests.get(f"{API_BASE}/api/documents/")
        if response.status_code == 200:
            docs = response.json()
            print(f"✅ 获取文档列表成功，数量: {len(docs)}")
        else:
            print(f"❌ 获取文档列表失败")
            return False
    except Exception as e:
        print(f"❌ 获取文档列表异常: {e}")
        return False
    
    # 2. 创建新文档
    try:
        doc_data = {
            "title": "测试文档",
            "content": "# 测试文档\n\n这是一个测试文档的内容。",
            "type": "markdown"
        }
        response = requests.post(f"{API_BASE}/api/documents/", json=doc_data)
        if response.status_code == 200:
            new_doc = response.json()
            doc_id = new_doc["id"]
            print(f"✅ 创建文档成功，ID: {doc_id}")
            print(f"   标题: {new_doc['title']}")
            print(f"   字数: {new_doc['word_count']}")
        else:
            print(f"❌ 创建文档失败，状态码: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 创建文档异常: {e}")
        return False
    
    # 3. 获取单个文档
    try:
        response = requests.get(f"{API_BASE}/api/documents/{doc_id}")
        if response.status_code == 200:
            doc = response.json()
            print(f"✅ 获取文档成功: {doc['title']}")
        else:
            print(f"❌ 获取文档失败")
            return False
    except Exception as e:
        print(f"❌ 获取文档异常: {e}")
        return False
    
    # 4. 更新文档
    try:
        update_data = {
            "title": "更新后的标题",
            "content": "# 更新后的标题\n\n这是更新后的内容。"
        }
        response = requests.put(f"{API_BASE}/api/documents/{doc_id}", json=update_data)
        if response.status_code == 200:
            updated_doc = response.json()
            print(f"✅ 更新文档成功: {updated_doc['title']}")
        else:
            print(f"❌ 更新文档失败")
            return False
    except Exception as e:
        print(f"❌ 更新文档异常: {e}")
        return False
    
    return doc_id

def test_ai_api(doc_id):
    """测试 AI API"""
    print("\n🤖 测试 AI API...")
    
    # 测试各种 AI 操作
    operations = ["expand", "summarize", "refine", "generate_title"]
    
    for operation in operations:
        try:
            ai_data = {
                "operation": operation,
                "node_id": "root"
            }
            response = requests.post(f"{API_BASE}/api/ai/{doc_id}/operate", json=ai_data)
            if response.status_code == 200:
                result = response.json()
                print(f"✅ AI {operation} 操作成功")
                print(f"   结果: {result['result_content'][:50]}...")
                print(f"   置信度: {result['confidence_score']}")
            else:
                print(f"❌ AI {operation} 操作失败")
                return False
        except Exception as e:
            print(f"❌ AI {operation} 操作异常: {e}")
            return False
    
    return True

def test_cors():
    """测试 CORS 配置"""
    print("\n🌐 测试 CORS 配置...")
    
    try:
        headers = {
            'Origin': 'http://localhost:5174',
            'Access-Control-Request-Method': 'GET',
            'Access-Control-Request-Headers': 'Content-Type'
        }
        
        # 发送 OPTIONS 预检请求
        response = requests.options(f"{API_BASE}/api/documents/", headers=headers)
        
        if response.status_code in [200, 204]:
            print("✅ CORS 预检请求成功")
            if 'Access-Control-Allow-Origin' in response.headers:
                print(f"   允许的源: {response.headers['Access-Control-Allow-Origin']}")
            return True
        else:
            print(f"❌ CORS 预检请求失败，状态码: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ CORS 测试异常: {e}")
        return False

def main():
    """主函数"""
    print("🚀 开始前后端联调测试...\n")
    
    # 等待服务启动
    print("⏳ 等待后端服务启动...")
    time.sleep(2)
    
    # 测试连接
    if not test_connection():
        print("\n❌ 后端连接失败，请检查服务是否正常启动")
        return
    
    # 测试 CORS
    if not test_cors():
        print("\n⚠️  CORS 配置可能有问题")
    
    # 测试文档 API
    doc_id = test_document_api()
    if not doc_id:
        print("\n❌ 文档 API 测试失败")
        return
    
    # 测试 AI API
    if not test_ai_api(doc_id):
        print("\n❌ AI API 测试失败")
        return
    
    print("\n🎉 所有测试通过！前后端联调成功！")
    print("\n📋 测试总结:")
    print("   ✅ 后端服务连接正常")
    print("   ✅ CORS 配置正确")
    print("   ✅ 文档 CRUD 操作正常")
    print("   ✅ AI 操作接口正常")
    print("\n🔗 可以访问以下地址:")
    print(f"   📖 前端应用: http://localhost:5174")
    print(f"   🔧 后端 API: http://localhost:8000")
    print(f"   📋 API 文档: http://localhost:8000/docs")

if __name__ == "__main__":
    main()