#!/bin/bash

echo "============================================================"
echo "Redfish 服务器管理工具 - 离线安装 (Linux)"
echo "============================================================"
echo ""

cd "$(dirname "$0")/.."

PACKAGES_DIR="packages"
VENV_DIR=".venv"

echo "[步骤 1/4] 检查 Python 环境..."

PYTHON_CMD=""
if command -v python3 &> /dev/null; then
    PYTHON_CMD="python3"
elif command -v python &> /dev/null; then
    PYTHON_CMD="python"
fi

if [ -z "$PYTHON_CMD" ]; then
    echo ""
    echo "错误: 未找到 Python"
    echo "最低要求: Python 3.8，推荐 3.9+"
    echo ""
    echo "请联系系统管理员安装 Python"
    exit 1
fi

PY_VERSION=$($PYTHON_CMD --version 2>&1 | awk '{print $2}')
PY_MAJOR=$(echo $PY_VERSION | cut -d. -f1)
PY_MINOR=$(echo $PY_VERSION | cut -d. -f2)

echo "找到 Python: $PY_VERSION"

if [ "$PY_MAJOR" -lt 3 ] || ([ "$PY_MAJOR" -eq 3 ] && [ "$PY_MINOR" -lt 8 ]); then
    echo "错误: Python 版本过低，最低要求 3.8"
    echo "当前版本: $PY_VERSION"
    exit 1
fi

if [ "$PY_MINOR" -lt 9 ]; then
    echo "提示: Python 3.9+ 更佳，当前版本 $PY_VERSION 可能存在兼容性问题"
fi
echo ""

echo "[步骤 2/4] 创建虚拟环境..."
if [ -d "$VENV_DIR" ]; then
    echo "虚拟环境已存在，跳过创建"
else
    $PYTHON_CMD -m venv $VENV_DIR
    if [ $? -ne 0 ]; then
        echo "错误: 创建虚拟环境失败"
        echo "可能缺少 python3-venv 包"
        exit 1
    fi
    echo "虚拟环境创建完成"
fi
echo ""

echo "[步骤 3/4] 安装依赖包..."
source $VENV_DIR/bin/activate

# 自动检测平台
ARCH=$(uname -m)
if [ "$ARCH" = "x86_64" ] || [ "$ARCH" = "amd64" ]; then
    if [ -d "$PACKAGES_DIR/linux_x64" ]; then
        PKG_PATH="$PACKAGES_DIR/linux_x64"
        echo "检测到 Linux x64 平台"
    else
        PKG_PATH="$PACKAGES_DIR"
        echo "使用通用包"
    fi
elif [ "$ARCH" = "aarch64" ] || [ "$ARCH" = "arm64" ]; then
    if [ -d "$PACKAGES_DIR/linux_arm64" ]; then
        PKG_PATH="$PACKAGES_DIR/linux_arm64"
        echo "检测到 Linux ARM64 平台"
    else
        PKG_PATH="$PACKAGES_DIR"
        echo "使用通用包"
    fi
else
    PKG_PATH="$PACKAGES_DIR"
    echo "使用通用包 (架构: $ARCH)"
fi

if [ ! -d "$PKG_PATH" ]; then
    echo "错误: 未找到依赖包目录 $PKG_PATH"
    echo "请先在有网环境运行: python3 tools/download_packages.py"
    exit 1
fi

echo "从 $PKG_PATH 安装依赖..."
pip install --no-index --find-links="$PKG_PATH" -r requirements.txt 2>/dev/null

if [ $? -ne 0 ]; then
    echo "尝试逐个安装..."
    for f in "$PKG_PATH"/*.whl "$PKG_PATH"/*.tar.gz; do
        [ -f "$f" ] && pip install --no-index --find-links="$PKG_PATH" "$f" 2>/dev/null
    done
fi

echo ""
echo "[步骤 4/4] 验证安装..."
python -c "import fastapi; import uvicorn; import requests" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "警告: 部分模块导入失败"
else
    echo "验证通过"
fi

echo ""
echo "============================================================"
echo "安装完成!"
echo "============================================================"
echo ""
echo "启动: ./start_backend.sh"
echo "访问: http://localhost:8000"
echo ""
echo "卸载: rm -rf $(pwd)"
echo ""
