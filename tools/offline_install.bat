@echo off
chcp 65001 >nul

echo ============================================================
echo Redfish 服务器管理工具 - 离线安装 (Windows)
echo ============================================================
echo.

cd /d "%~dp0.."

set PACKAGES_DIR=packages
set VENV_DIR=.venv

echo [步骤 1/4] 检查 Python 环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误: 未找到 Python
    echo 最低要求: Python 3.8，推荐 3.9+
    echo 请安装 Python 后重试
    pause
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PY_VERSION=%%i
echo 找到 Python: %PY_VERSION%
echo.

echo [步骤 2/4] 创建虚拟环境...
if exist %VENV_DIR% (
    echo 虚拟环境已存在，跳过创建
) else (
    python -m venv %VENV_DIR%
    if errorlevel 1 (
        echo 错误: 创建虚拟环境失败
        pause
        exit /b 1
    )
    echo 虚拟环境创建完成
)
echo.

echo [步骤 3/4] 安装依赖包...
call %VENV_DIR%\Scripts\activate.bat

if exist "%PACKAGES_DIR%\win_x64" (
    set PKG_PATH=%PACKAGES_DIR%\win_x64
    echo 检测到 Windows x64 平台
) else (
    set PKG_PATH=%PACKAGES_DIR%
    echo 使用通用包
)

if not exist "%PKG_PATH%" (
    echo 错误: 未找到依赖包目录
    echo 请先在有网环境运行: python tools\download_packages.py
    pause
    exit /b 1
)

echo 从 %PKG_PATH% 安装依赖...
pip install --no-index --find-links=%PKG_PATH% -r requirements.txt 2>nul

if errorlevel 1 (
    echo 尝试逐个安装...
    for %%f in (%PKG_PATH%\*.whl %PKG_PATH%\*.tar.gz) do (
        pip install --no-index --find-links=%PKG_PATH% "%%f" 2>nul
    )
)

echo.
echo [步骤 4/4] 验证安装...
python -c "import fastapi; import uvicorn; import requests" 2>nul
if errorlevel 1 (
    echo 警告: 部分模块导入失败
) else (
    echo 验证通过
)

echo.
echo ============================================================
echo 安装完成!
echo ============================================================
echo.
echo 启动: start_backend.bat
echo 访问: http://localhost:8000
echo.
echo 卸载: 直接删除整个目录即可
echo.
pause
