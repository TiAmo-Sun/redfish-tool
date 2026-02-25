@echo off
echo ========================================
echo Redfish 服务器管理工具 - 启动脚本
echo ========================================
echo.

cd /d %~dp0

if not exist ".venv\Scripts\activate.bat" (
    echo 错误: 虚拟环境不存在，请先创建虚拟环境
    echo 运行: python -m venv .venv
    pause
    exit /b 1
)

call .venv\Scripts\activate.bat

pip show fastapi >nul 2>&1
if errorlevel 1 (
    echo 正在安装依赖...
    pip install -r requirements.txt
)

echo.
echo 启动后端服务...
echo 后端地址: http://localhost:8000
echo API 文档: http://localhost:8000/docs
echo.

cd backend
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
