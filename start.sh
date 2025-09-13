#!/bin/bash

# AI文档编辑器启动脚本

echo "🚀 启动 AI 文档编辑器..."

# 检查是否在正确的目录
if [ ! -f "backend/main.py" ] || [ ! -f "frontend/package.json" ]; then
    echo "❌ 错误：请在项目根目录运行此脚本"
    exit 1
fi

# 启动后端
echo "📚 启动后端服务..."
cd backend
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!
cd ..

# 等待后端启动
echo "⏳ 等待后端服务启动..."
sleep 3

# 启动前端
echo "🎨 启动前端服务..."
cd frontend
npm run dev &
FRONTEND_PID=$!
cd ..

echo "✅ 服务启动完成！"
echo "📖 前端地址: http://localhost:5173"
echo "🔧 后端地址: http://localhost:8000"
echo "📋 API文档: http://localhost:8000/docs"
echo ""
echo "按 Ctrl+C 停止所有服务..."

# 等待中断信号
trap "echo '🛑 正在停止服务...'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit" INT

# 保持脚本运行
wait