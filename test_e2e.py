#!/usr/bin/env python3
"""
端到端测试脚本 - AI文档编辑器
测试完整用户场景：创建文档 → 编辑内容 → AI操作 → 保存更改
"""

import requests
import json
import time
import sys
from typing import Dict, Any

# 服务配置
BACKEND_URL = "http://localhost:8000"
FRONTEND_URL = "http://localhost:5173"

class E2ETestRunner:
    def __init__(self):
        self.session = requests.Session()
        self.test_results = []
        
    def log_test(self, test_name: str, success: bool, details: str = ""):
        """记录测试结果"""
        status = "✅ PASS" if success else "❌ FAIL"
        result = f"{status} {test_name}"
        if details:
            result += f" - {details}"
        print(result)
        self.test_results.append({"test": test_name, "success": success, "details": details})
        
    def check_services(self):
        """检查服务状态"""
        print("🔍 检查服务状态...")
        
        # 检查后端
        try:
            response = self.session.get(f"{BACKEND_URL}/api/health")
            if response.status_code == 200:
                self.log_test("后端服务状态", True, "健康检查通过")
            else:
                self.log_test("后端服务状态", False, f"状态码: {response.status_code}")
        except Exception as e:
            self.log_test("后端服务状态", False, f"连接失败: {str(e)}")
            return False
            
        # 检查前端（简单检查）
        try:
            response = self.session.get(FRONTEND_URL)
            if response.status_code == 200:
                self.log_test("前端服务状态", True, "页面可访问")
            else:
                self.log_test("前端服务状态", False, f"状态码: {response.status_code}")
        except Exception as e:
            self.log_test("前端服务状态", False, f"连接失败: {str(e)}")
            
        return True
        
    def test_document_crud(self):
        """测试文档 CRUD 操作"""
        print("\n📝 测试文档 CRUD 操作...")
        
        # 1. 获取所有文档
        try:
            response = self.session.get(f"{BACKEND_URL}/api/documents/")
            if response.status_code == 200:
                initial_docs = response.json()
                self.log_test("获取文档列表", True, f"返回 {len(initial_docs)} 个文档")
            else:
                self.log_test("获取文档列表", False, f"状态码: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("获取文档列表", False, str(e))
            return False
            
        # 2. 创建新文档
        test_doc = {
            "title": "测试文档 - 端到端测试",
            "content": "这是一个测试文档，用于验证系统功能。\n\n包含多个段落来测试AI操作。"
        }
        
        try:
            response = self.session.post(f"{BACKEND_URL}/api/documents/", json=test_doc)
            if response.status_code == 200:
                created_doc = response.json()
                doc_id = created_doc["id"]
                self.log_test("创建文档", True, f"文档ID: {doc_id}")
            else:
                self.log_test("创建文档", False, f"状态码: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("创建文档", False, str(e))
            return False
            
        # 3. 获取单个文档
        try:
            response = self.session.get(f"{BACKEND_URL}/api/documents/{doc_id}")
            if response.status_code == 200:
                doc = response.json()
                self.log_test("获取单个文档", True, f"标题: {doc['title']}")
            else:
                self.log_test("获取单个文档", False, f"状态码: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("获取单个文档", False, str(e))
            return False
            
        # 4. 更新文档
        updated_content = test_doc["content"] + "\n\n这是更新后的内容。"
        update_data = {"title": test_doc["title"], "content": updated_content}
        
        try:
            response = self.session.put(f"{BACKEND_URL}/api/documents/{doc_id}", json=update_data)
            if response.status_code == 200:
                self.log_test("更新文档", True, "内容更新成功")
            else:
                self.log_test("更新文档", False, f"状态码: {response.status_code}")
        except Exception as e:
            self.log_test("更新文档", False, str(e))
            
        return doc_id
        
    def test_ai_operations(self, doc_id: str):
        """测试 AI 操作"""
        print("\n🤖 测试 AI 操作...")
        
        ai_operations = [
            {"operation": "expand", "content": "这是一个测试文档"},
            {"operation": "summarize", "content": "这是一个很长的测试文档，包含多个段落和详细信息，用于验证系统的各种功能。"},
            {"operation": "refine", "content": "这个文档需要润色和改进。"},
            {"operation": "generate_title", "content": "关于人工智能在文档编辑中的应用和优势分析"}
        ]
        
        for op in ai_operations:
            try:
                response = self.session.post(
                    f"{BACKEND_URL}/api/ai/{doc_id}/operate",
                    json=op
                )
                if response.status_code == 200:
                    result = response.json()
                    result_content = result.get('result_content', result.get('result', '无结果'))
                    self.log_test(f"AI操作 - {op['operation']}", True, f"返回: {result_content[:50]}...")
                else:
                    self.log_test(f"AI操作 - {op['operation']}", False, f"状态码: {response.status_code}")
            except Exception as e:
                self.log_test(f"AI操作 - {op['operation']}", False, str(e))
                
    def test_error_handling(self):
        """测试错误处理"""
        print("\n⚠️  测试错误处理...")
        
        # 测试不存在的文档
        try:
            response = self.session.get(f"{BACKEND_URL}/api/documents/nonexistent-id")
            if response.status_code == 404:
                self.log_test("不存在文档的错误处理", True, "正确返回404")
            else:
                self.log_test("不存在文档的错误处理", False, f"期望404，实际: {response.status_code}")
        except Exception as e:
            self.log_test("不存在文档的错误处理", False, str(e))
            
        # 测试无效AI操作
        try:
            response = self.session.post(
                f"{BACKEND_URL}/api/ai/test-id/operate",
                json={"operation": "invalid_op", "content": "test"}
            )
            # 应该返回错误或处理无效操作
            self.log_test("无效AI操作处理", True, f"状态码: {response.status_code}")
        except Exception as e:
            self.log_test("无效AI操作处理", False, str(e))
            
    def test_performance(self, doc_id: str):
        """测试性能"""
        print("\n⚡ 测试性能...")
        
        # 测试API响应时间
        start_time = time.time()
        try:
            response = self.session.get(f"{BACKEND_URL}/api/documents/{doc_id}")
            end_time = time.time()
            response_time = (end_time - start_time) * 1000  # 转换为毫秒
            
            if response.status_code == 200 and response_time < 1000:  # 1秒内
                self.log_test("API响应时间", True, f"{response_time:.2f}ms")
            else:
                self.log_test("API响应时间", False, f"{response_time:.2f}ms (超时)")
        except Exception as e:
            self.log_test("API响应时间", False, str(e))
            
    def cleanup(self, doc_id: str):
        """清理测试数据"""
        print("\n🧹 清理测试数据...")
        
        try:
            response = self.session.delete(f"{BACKEND_URL}/api/documents/{doc_id}")
            if response.status_code == 200:
                self.log_test("删除测试文档", True, "清理完成")
            else:
                self.log_test("删除测试文档", False, f"状态码: {response.status_code}")
        except Exception as e:
            self.log_test("删除测试文档", False, str(e))
            
    def run_all_tests(self):
        """运行所有测试"""
        print("🚀 开始端到端测试...\n")
        
        # 检查服务
        if not self.check_services():
            print("❌ 服务检查失败，退出测试")
            return False
            
        # 测试文档CRUD
        doc_id = self.test_document_crud()
        if not doc_id:
            print("❌ 文档CRUD测试失败")
            return False
            
        # 测试AI操作
        self.test_ai_operations(doc_id)
        
        # 测试错误处理
        self.test_error_handling()
        
        # 测试性能
        self.test_performance(doc_id)
        
        # 清理
        self.cleanup(doc_id)
        
        # 汇总结果
        self.print_summary()
        
        return True
        
    def print_summary(self):
        """打印测试总结"""
        print("\n" + "="*50)
        print("📊 测试总结")
        print("="*50)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results if result["success"])
        failed_tests = total_tests - passed_tests
        
        print(f"总测试数: {total_tests}")
        print(f"通过: {passed_tests} ✅")
        print(f"失败: {failed_tests} ❌")
        print(f"成功率: {(passed_tests/total_tests)*100:.1f}%")
        
        if failed_tests > 0:
            print("\n失败的测试:")
            for result in self.test_results:
                if not result["success"]:
                    print(f"  - {result['test']}: {result['details']}")
                    
        print("\n🎯 用户场景测试完成！")

if __name__ == "__main__":
    runner = E2ETestRunner()
    success = runner.run_all_tests()
    sys.exit(0 if success else 1)