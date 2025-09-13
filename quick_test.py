#!/usr/bin/env python3
"""
快速API测试
"""

import requests
import json

def test_apis():
    # 测试获取文档列表
    response = requests.get('http://localhost:8000/api/documents/')
    print('📄 获取文档列表:', response.json())

    # 创建测试文档
    doc_data = {'title': '前端测试文档', 'content': '这是一个通过前端创建的测试文档。\n\n包含多个段落用于测试 AI 功能。'}
    response = requests.post('http://localhost:8000/api/documents/', json=doc_data)
    created_doc = response.json()
    print('✅ 创建文档ID:', created_doc['id'])

    # 测试 AI 操作
    ai_data = {'operation': 'expand', 'content': '测试内容'}
    response = requests.post(f'http://localhost:8000/api/ai/{created_doc["id"]}/operate', json=ai_data)
    ai_result = response.json()
    print('🤖 AI 操作结果:', ai_result['result_content'][:50] + '...')
    
    # 获取更新后的文档列表
    response = requests.get('http://localhost:8000/api/documents/')
    docs = response.json()
    print(f'📚 现在有 {len(docs)} 个文档')
    
    return created_doc['id']

if __name__ == "__main__":
    doc_id = test_apis()
    print(f"\n🎯 测试完成！文档ID: {doc_id}")
    print("可以在前端界面查看：http://localhost:5173")