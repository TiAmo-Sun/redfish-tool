@echo off
echo ========================================
echo Redfish 构建生产版本
echo ========================================
echo.

cd /d %~dp0

echo 安装前端依赖...
cd frontend
call npm install

echo.
echo 构建前端...
call npm run build

echo.
echo 构建完成!
echo 静态文件位于 dist/ 目录
echo.
pause
