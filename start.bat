@echo off
echo 正在启动AI文档编辑器...

echo 启动后端服务...
start "Backend" cmd /k "cd /d "%~dp0backend" && python -m uvicorn main:app --reload --port 8000 --host 0.0.0.0"

echo 等待后端启动...
timeout /t 3 /nobreak > nul

echo 启动前端服务...
start "Frontend" cmd /k "cd /d "%~dp0frontend" && npm run dev"

echo 等待前端启动...
timeout /t 5 /nobreak > nul

echo 正在检查服务状态...
python quick_test.py

echo.
echo =====================================================
echo  AI文档编辑器启动完成！
echo =====================================================
echo  前端地址: http://localhost:5173
echo  HTML测试页面: http://localhost:5173/test.html  
echo  后端API: http://localhost:8000
echo  API文档: http://localhost:8000/docs
echo =====================================================
echo.
pause