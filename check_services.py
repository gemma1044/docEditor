import requests
import time

try:
    print('=== 服务检查 ===')
    # 检查前端
    resp = requests.get('http://localhost:5173', timeout=10)
    print(f'前端响应码: {resp.status_code}')
    print(f'前端内容长度: {len(resp.text)}')
    if 'AI文档编辑器' in resp.text:
        print('✅ 前端内容正常')
    else:
        print('❌ 前端内容异常')
        print('内容预览:', resp.text[:200])
    
    # 检查后端
    resp = requests.get('http://localhost:8000/api/health', timeout=10)
    print(f'后端健康检查: {resp.json()}')
    
    print('\n=== 尝试访问 ===')
    print('前端地址: http://localhost:5173')
    print('后端地址: http://localhost:8000')
    
except Exception as e:
    print(f'检查失败: {e}')