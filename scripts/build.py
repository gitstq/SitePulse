#!/usr/bin/env python3
"""
SitePulse 打包脚本
构建可执行文件
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def clean_build():
    """清理构建目录"""
    dirs_to_clean = ['build', 'dist']
    for dir_name in dirs_to_clean:
        if os.path.exists(dir_name):
            print(f"🗑️  清理 {dir_name}/")
            shutil.rmtree(dir_name)

def build_frontend():
    """构建前端"""
    frontend_dir = Path(__file__).parent.parent / "frontend"
    
    print("📦 安装前端依赖...")
    result = subprocess.run(
        ["npm", "install"],
        cwd=str(frontend_dir),
        capture_output=True,
        text=True
    )
    if result.returncode != 0:
        print(f"❌ 前端依赖安装失败: {result.stderr}")
        return False
    
    print("🔨 构建前端...")
    result = subprocess.run(
        ["npm", "run", "build"],
        cwd=str(frontend_dir),
        capture_output=True,
        text=True
    )
    if result.returncode != 0:
        print(f"❌ 前端构建失败: {result.stderr}")
        return False
    
    print("✅ 前端构建完成")
    return True

def create_pyinstaller_spec():
    """创建PyInstaller配置文件"""
    spec_content = '''# -*- mode: python ; coding: utf-8 -*-
import sys
from pathlib import Path

block_cipher = None

# 获取项目路径
project_root = Path(__file__).parent
backend_dir = project_root / "backend"
frontend_dist = project_root / "frontend" / "dist"

# 添加数据文件
data_files = []
if frontend_dist.exists():
    data_files.append((str(frontend_dist), "frontend/dist"))

a = Analysis(
    [str(backend_dir / "main.py")],
    pathex=[str(backend_dir)],
    binaries=[],
    datas=data_files,
    hiddenimports=[
        'uvicorn.logging',
        'uvicorn.loops',
        'uvicorn.loops.auto',
        'uvicorn.protocols',
        'uvicorn.protocols.http',
        'uvicorn.protocols.http.auto',
        'uvicorn.protocols.websockets',
        'uvicorn.protocols.websockets.auto',
        'uvicorn.lifespan',
        'uvicorn.lifespan.on',
        'sqlalchemy.ext.baked',
        'apscheduler.schedulers.asyncio',
        'apscheduler.triggers.interval',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='SitePulse',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
'''
    
    spec_path = Path(__file__).parent.parent / "SitePulse.spec"
    with open(spec_path, 'w') as f:
        f.write(spec_content)
    
    return spec_path

def build_executable():
    """构建可执行文件"""
    print("🔧 创建PyInstaller配置...")
    spec_path = create_pyinstaller_spec()
    
    print("📦 打包可执行文件...")
    result = subprocess.run(
        [sys.executable, "-m", "PyInstaller", str(spec_path), "--clean"],
        capture_output=True,
        text=True
    )
    
    if result.returncode != 0:
        print(f"❌ 打包失败: {result.stderr}")
        return False
    
    print("✅ 可执行文件构建完成")
    return True

def create_startup_script():
    """创建启动脚本"""
    if sys.platform == "win32":
        script_content = '''@echo off
echo Starting SitePulse...
start "" "SitePulse.exe"
timeout /t 2 >nul
start http://localhost:8000
'''
        script_name = "启动.bat"
    else:
        script_content = '''#!/bin/bash
echo "Starting SitePulse..."
./SitePulse &
sleep 2
open http://localhost:8000 || xdg-open http://localhost:8000
'''
        script_name = "start.sh"
    
    dist_dir = Path(__file__).parent.parent / "dist"
    script_path = dist_dir / script_name
    
    with open(script_path, 'w') as f:
        f.write(script_content)
    
    if sys.platform != "win32":
        os.chmod(script_path, 0o755)
    
    print(f"✅ 创建启动脚本: {script_name}")

def main():
    print("🚀 SitePulse 打包工具\n")
    
    # 清理旧构建
    clean_build()
    
    # 构建前端
    if not build_frontend():
        print("❌ 构建失败")
        sys.exit(1)
    
    # 构建可执行文件
    if not build_executable():
        print("❌ 构建失败")
        sys.exit(1)
    
    # 创建启动脚本
    create_startup_script()
    
    print("\n✅ 构建完成!")
    print(f"📦 输出目录: {Path(__file__).parent.parent / 'dist'}")
    print("\n使用说明:")
    print("1. 进入 dist/ 目录")
    if sys.platform == "win32":
        print("2. 双击运行 '启动.bat'")
    else:
        print("2. 运行 ./start.sh")
    print("3. 浏览器会自动打开 http://localhost:8000")

if __name__ == "__main__":
    main()
