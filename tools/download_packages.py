#!/usr/bin/env python3
"""
离线依赖包下载脚本
在有网络的环境运行此脚本，下载所有依赖包到 packages 目录
支持多平台：Windows x64, Linux x64, Linux ARM64
"""

import subprocess
import sys
import os
import platform

PACKAGES_DIR = "packages"
SCRIPT_PACKAGES_DIR = "tools/script_packages"

REQUIREMENTS = [
    "fastapi>=0.104.0",
    "uvicorn>=0.24.0", 
    "requests>=2.31.0",
    "jsonpath-ng>=1.6.0",
    "python-multipart>=0.0.6",
]

SCRIPT_REQUIREMENTS = [
    "requests>=2.31.0",
]

PLATFORMS = [
    {
        "name": "Windows x64",
        "dir": "win_x64",
        "python_version": "3.9",
        "platform": "win_amd64",
    },
    {
        "name": "Linux x64 (BClinux/欧拉)",
        "dir": "linux_x64",
        "python_version": "3.9",
        "platform": "manylinux2014_x86_64",
    },
    {
        "name": "Linux ARM64 (BCLinux/欧拉)",
        "dir": "linux_arm64",
        "python_version": "3.9",
        "platform": "manylinux2014_aarch64",
    },
]

def download_packages(requirements, target_dir, python_version=None, platform_name=None):
    if not os.path.exists(target_dir):
        os.makedirs(target_dir)
    
    print(f"正在下载依赖包到: {target_dir}")
    
    cmd = [
        sys.executable, "-m", "pip", "download",
        "-d", target_dir,
    ]
    
    if python_version and platform_name:
        cmd.extend([
            "--python-version", python_version,
            "--platform", platform_name,
            "--only-binary", ":all:",
        ])
    
    cmd.extend(requirements)
    
    print(f"执行命令: {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"警告: {result.stderr}")
        return False
    
    print(f"下载完成!")
    return True

def main():
    print("=" * 60)
    print("Redfish 工具离线依赖包下载")
    print("=" * 60)
    print()
    
    print("当前系统:", platform.system())
    print("当前 Python:", sys.version)
    print()
    print("最低 Python 版本要求: 3.8 (推荐 3.9+)")
    print()
    
    print("[1/5] 下载当前平台依赖包...")
    download_packages(REQUIREMENTS, PACKAGES_DIR)
    
    print()
    print("[2/5] 下载导出脚本依赖包...")
    download_packages(SCRIPT_REQUIREMENTS, SCRIPT_PACKAGES_DIR)
    
    for i, plat in enumerate(PLATFORMS, start=3):
        print()
        print(f"[{i}/5] 下载 {plat['name']} 平台包...")
        target_dir = os.path.join(PACKAGES_DIR, plat["dir"])
        success = download_packages(
            REQUIREMENTS, 
            target_dir,
            plat["python_version"],
            plat["platform"]
        )
        if not success:
            print(f"警告: {plat['name']} 平台包下载失败，跳过")
    
    print()
    print("=" * 60)
    print("下载完成!")
    print("=" * 60)
    print()
    print("目录结构:")
    print(f"  {PACKAGES_DIR}/              - 当前平台通用包")
    print(f"  {PACKAGES_DIR}/win_x64/      - Windows x64")
    print(f"  {PACKAGES_DIR}/linux_x64/    - Linux x64 (BCLinux/欧拉)")
    print(f"  {PACKAGES_DIR}/linux_arm64/  - Linux ARM64 (BCLinux/欧拉)")
    print(f"  {SCRIPT_PACKAGES_DIR}/       - 导出脚本依赖包")
    print()
    print("下一步:")
    print("1. 将整个项目目录打包")
    print("2. 拷贝到内网环境")
    print("3. 运行 offline_install.bat (Windows) 或 offline_install.sh (Linux)")
    print()
    print("Python 要求: 最低 3.8，推荐 3.9+")

if __name__ == "__main__":
    main()
