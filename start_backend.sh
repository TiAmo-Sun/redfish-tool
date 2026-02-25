#!/bin/bash

echo "============================================================"
echo "Redfish 服务器管理工具 - 启动后端服务"
echo "============================================================"
echo ""

cd "$(dirname "$0")"

if [ ! -d ".venv" ]; then
    echo "错误: 虚拟环境不存在，请先运行 tools/offline_install.sh"
    exit 1
fi

source .venv/bin/activate

pip show fastapi &> /dev/null
if [ $? -ne 0 ]; then
    echo "正在检查依赖..."
    pip install -r requirements.txt
fi

echo ""
echo "启动后端服务..."
echo "后端地址: http://localhost:8000"
echo "API 文档: http://localhost:8000/docs"
echo ""

cd backend
python -m uvicorn main:app --host 0.0.0.0 --port 8000
