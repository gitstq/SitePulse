#!/usr/bin/env python3
"""
SitePulse 启动脚本
一键启动监控服务
"""

import os
import sys
import subprocess
import argparse
import webbrowser
import time
from pathlib import Path

def check_dependencies():
    """检查依赖是否安装"""
    try:
        import fastapi
        import sqlalchemy
        import httpx
        import apscheduler
        print("✅ Python依赖检查通过")
        return True
    except ImportError as e:
        print(f"❌ 缺少依赖: {e}")
        print("请运行: pip install -r backend/requirements.txt")
        return False

def init_database():
    """初始化数据库"""
    backend_dir = Path(__file__).parent.parent / "backend"
    sys.path.insert(0, str(backend_dir))
    
    from models import init_db
    db_path = backend_dir / "sitepulse.db"
    
    if not db_path.exists():
        print("🗄️  初始化数据库...")
        init_db(f"sqlite:///{db_path}")
        print("✅ 数据库初始化完成")
    else:
        print("✅ 数据库已存在")

def start_backend(host="0.0.0.0", port=8000, reload=False):
    """启动后端服务"""
    backend_dir = Path(__file__).parent.parent / "backend"
    
    cmd = [
        sys.executable, "-m", "uvicorn",
        "main:app",
        "--host", host,
        "--port", str(port),
    ]
    
    if reload:
        cmd.append("--reload")
    
    print(f"🚀 启动后端服务: http://{host}:{port}")
    
    env = os.environ.copy()
    env["PYTHONPATH"] = str(backend_dir)
    
    return subprocess.Popen(cmd, cwd=str(backend_dir), env=env)

def start_frontend():
    """启动前端开发服务器"""
    frontend_dir = Path(__file__).parent.parent / "frontend"
    
    if not (frontend_dir / "node_modules").exists():
        print("📦 安装前端依赖...")
        subprocess.run(["npm", "install"], cwd=str(frontend_dir), check=True)
    
    print("🚀 启动前端开发服务器: http://localhost:3000")
    
    return subprocess.Popen(
        ["npm", "run", "dev"],
        cwd=str(frontend_dir)
    )

def build_frontend():
    """构建前端"""
    frontend_dir = Path(__file__).parent.parent / "frontend"
    
    if not (frontend_dir / "node_modules").exists():
        print("📦 安装前端依赖...")
        subprocess.run(["npm", "install"], cwd=str(frontend_dir), check=True)
    
    print("🔨 构建前端...")
    subprocess.run(["npm", "run", "build"], cwd=str(frontend_dir), check=True)
    print("✅ 前端构建完成")

def main():
    parser = argparse.ArgumentParser(description="SitePulse 启动脚本")
    parser.add_argument("--host", default="0.0.0.0", help="绑定地址")
    parser.add_argument("--port", type=int, default=8000, help="端口")
    parser.add_argument("--reload", action="store_true", help="开发模式（自动重载）")
    parser.add_argument("--dev", action="store_true", help="同时启动前端开发服务器")
    parser.add_argument("--build", action="store_true", help="构建前端")
    parser.add_argument("--open", action="store_true", help="自动打开浏览器")
    
    args = parser.parse_args()
    
    # 检查依赖
    if not check_dependencies():
        sys.exit(1)
    
    # 构建前端
    if args.build:
        build_frontend()
        return
    
    # 初始化数据库
    init_database()
    
    processes = []
    
    try:
        # 启动后端
        backend_proc = start_backend(args.host, args.port, args.reload)
        processes.append(backend_proc)
        
        # 等待后端启动
        time.sleep(2)
        
        # 启动前端开发服务器
        if args.dev:
            frontend_proc = start_frontend()
            processes.append(frontend_proc)
            if args.open:
                time.sleep(3)
                webbrowser.open("http://localhost:3000")
        else:
            if args.open:
                webbrowser.open(f"http://{args.host}:{args.port}")
        
        print("\n✅ SitePulse 已启动!")
        print(f"📊 访问地址: http://{args.host}:{args.port}")
        print("\n按 Ctrl+C 停止服务\n")
        
        # 等待进程
        for proc in processes:
            proc.wait()
            
    except KeyboardInterrupt:
        print("\n\n🛑 正在停止服务...")
        for proc in processes:
            proc.terminate()
            proc.wait()
        print("✅ 服务已停止")
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        for proc in processes:
            proc.terminate()
        sys.exit(1)

if __name__ == "__main__":
    main()
