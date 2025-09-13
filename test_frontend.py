import requests

try:
    # 测试主页
    resp = requests.get('http://localhost:5173', timeout=10)
    print(f'主页响应码: {resp.status_code}')
    
    # 测试HTML页面
    resp2 = requests.get('http://localhost:5173/test.html', timeout=10)
    print(f'HTML测试页面响应码: {resp2.status_code}')
    
    if resp2.status_code == 200:
        print('✅ HTML页面可以访问！')
        print('请在浏览器访问: http://localhost:5173/test.html')
    elif resp.status_code == 200:
        if 'AI文档编辑器' in resp.text:
            print('✅ React应用正常运行！')
            print('请在浏览器访问: http://localhost:5173')
        else:
            print('❌ React应用内容异常')
            print('内容预览:', resp.text[:200])
    else:
        print('❌ 前端访问失败')
        print('主页内容:', resp.text[:100])
        print('HTML页面内容:', resp2.text[:100])
        
except Exception as e:
    print(f'访问失败: {e}')