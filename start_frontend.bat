@echo off
echo ========================================
echo Redfish 前端开发服务器
echo ========================================
echo.

cd /d %~dp0frontend

if not exist "node_modules" (
    echo 正在安装前端依赖...
    call npm install
)

echo.
echo 启动前端开发服务器...
echo 前端地址: http://localhost:3000
echo.

call npm run dev
