# SitePulse 🌐

<p align="center">
  <img src="https://img.shields.io/badge/version-1.0.0-blue.svg" alt="Version">
  <img src="https://img.shields.io/badge/license-MIT-green.svg" alt="License">
  <img src="https://img.shields.io/badge/python-3.8+-blue.svg" alt="Python">
  <img src="https://img.shields.io/badge/react-18+-61DAFB.svg" alt="React">
</p>

<p align="center">
  <b>智能网站监控与可用性检测平台</b><br>
  <b>Intelligent Website Monitoring & Availability Detection Platform</b>
</p>

<p align="center">
  <a href="README.zh-CN.md">简体中文</a> |
  <a href="README.zh-TW.md">繁體中文</a> |
  <a href="README.md">English</a>
</p>

---

## 🎉 项目介绍

**SitePulse** 是一个开源的智能网站监控与可用性检测平台，专为开发者和运维团队设计。它能够实时监控您的网站状态，及时发现故障并发送告警通知，帮助您保障服务的稳定性和可用性。

### 灵感来源

本项目灵感来源于 GitHub Trending 上的 [Scrapling](https://github.com/D4Vinci/Scrapling) 项目，借鉴了其自适应和轻量级的设计理念，但专注于网站监控领域，提供更专业的可用性检测解决方案。

### 自研差异化亮点

- 🚀 **零配置开箱即用** - 无需复杂配置，一键启动即可使用
- 🌐 **中国大陆网络优化** - 针对国内网络环境进行特殊优化
- 📱 **响应式设计** - 完美支持桌面端和移动端访问
- 🔔 **多通道告警** - 支持 Webhook、钉钉、企业微信等多种通知方式
- 📊 **可视化Dashboard** - 直观的数据展示和趋势分析

---

## ✨ 核心特性

### 🎯 智能监控
- **多协议支持** - HTTP/HTTPS 网站监控
- **灵活配置** - 自定义检测间隔、超时时间、期望状态码
- **智能告警** - 连续失败检测，避免误报
- **历史趋势** - 24小时响应时间趋势图表

### 🔔 告警通知
- **Webhook** - 支持自定义 Webhook 回调
- **钉钉** - 钉钉机器人告警通知
- **企业微信** - 企业微信机器人告警
- **恢复通知** - 网站恢复时自动通知

### 📊 数据可视化
- **实时监控** - 实时查看所有监控任务状态
- **统计报表** - 可用率、平均响应时间等关键指标
- **历史记录** - 完整的检测历史和告警记录
- **趋势分析** - 响应时间趋势图表

### 🛠️ 技术特性
- **轻量级** - 单文件可执行程序，无需依赖
- **跨平台** - 支持 Windows、macOS、Linux
- **高性能** - 异步检测引擎，支持大规模监控
- **易扩展** - 模块化设计，易于二次开发

---

## 🚀 快速开始

### 环境要求

- Python 3.8+
- Node.js 16+ (开发模式)
- 现代浏览器 (Chrome/Firefox/Edge/Safari)

### 安装步骤

#### 方式一：使用可执行文件 (推荐)

1. 从 [Releases](https://github.com/gitstq/SitePulse/releases) 页面下载对应平台的可执行文件
2. 解压并运行启动脚本
3. 浏览器会自动打开 http://localhost:8000

#### 方式二：源码运行

```bash
# 克隆仓库
git clone https://github.com/gitstq/SitePulse.git
cd SitePulse

# 安装后端依赖
pip install -r backend/requirements.txt

# 安装前端依赖并构建
cd frontend
npm install
npm run build
cd ..

# 启动服务
python scripts/start.py --open
```

#### 方式三：开发模式

```bash
# 同时启动后端和前端开发服务器
python scripts/start.py --dev --open
```

---

## 📖 详细使用指南

### 添加监控任务

1. 点击"监控任务"页面右上角的"添加监控"按钮
2. 填写监控信息：
   - **名称** - 监控任务的名称（如：公司官网）
   - **URL** - 要监控的网站地址
   - **请求方法** - GET/POST/PUT/DELETE 等
   - **检测间隔** - 检测频率（秒）
   - **超时时间** - 请求超时时间（秒）
   - **期望状态码** - 预期的 HTTP 状态码
3. 配置告警通知（可选）
4. 点击"保存"

### 配置告警通知

1. 进入"设置"页面
2. 点击"添加渠道"
3. 选择通知类型并填写配置：
   - **Webhook** - 填写 Webhook URL
   - **钉钉** - 填写钉钉机器人 Webhook 和密钥
   - **企业微信** - 填写企业微信机器人 Webhook
4. 点击"测试"验证配置
5. 在监控任务中启用告警

### 查看监控数据

- **仪表盘** - 查看所有监控任务的整体状态和统计数据
- **监控任务** - 管理所有监控任务，查看详细状态
- **告警记录** - 查看历史告警通知

---

## 💡 设计思路与迭代规划

### 技术选型原因

| 技术 | 选型原因 |
|------|---------|
| **FastAPI** | 高性能异步Web框架，自动生成API文档 |
| **React** | 组件化开发，生态丰富，性能优秀 |
| **Tailwind CSS** | 实用优先的CSS框架，快速构建界面 |
| **SQLAlchemy** | Python最流行的ORM，支持多种数据库 |
| **APScheduler** | 强大的任务调度库，支持多种触发器 |

### 后续功能迭代计划

#### v1.1.0 (计划中)
- [ ] 邮件告警支持
- [ ] 监控任务分组管理
- [ ] 自定义请求头
- [ ] SSL证书过期监控

#### v1.2.0 (计划中)
- [ ] 多用户支持
- [ ] API密钥管理
- [ ] 数据导出功能
- [ ] 性能优化

#### v2.0.0 (规划中)
- [ ] 分布式监控节点
- [ ] 全球监控点
- [ ] 高级数据分析
- [ ] 移动端App

### 社区贡献方向

- 🌐 更多通知渠道支持
- 🌍 多语言界面支持
- 📊 更多图表类型
- 🔌 插件系统

---

## 📦 打包与部署指南

### 构建可执行文件

```bash
# 运行打包脚本
python scripts/build.py

# 输出目录: dist/
# - SitePulse (或 SitePulse.exe)
# - 启动脚本 (start.sh / 启动.bat)
```

### Docker 部署

```dockerfile
# Dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY backend/requirements.txt .
RUN pip install -r requirements.txt

COPY backend/ ./backend/
COPY frontend/dist/ ./frontend/dist/

WORKDIR /app/backend
EXPOSE 8000

CMD ["python", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

```bash
# 构建镜像
docker build -t sitepulse .

# 运行容器
docker run -d -p 8000:8000 -v $(pwd)/data:/app/data sitepulse
```

### 生产环境部署

1. **使用 PostgreSQL**
   ```bash
   export DATABASE_URL="postgresql://user:password@localhost/sitepulse"
   ```

2. **使用 Nginx 反向代理**
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;
       
       location / {
           proxy_pass http://localhost:8000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
   }
   ```

3. **使用 systemd 服务**
   ```ini
   # /etc/systemd/system/sitepulse.service
   [Unit]
   Description=SitePulse Monitoring Service
   After=network.target

   [Service]
   Type=simple
   User=sitepulse
   WorkingDirectory=/opt/sitepulse/backend
   ExecStart=/opt/sitepulse/venv/bin/python -m uvicorn main:app --host 0.0.0.0 --port 8000
   Restart=always

   [Install]
   WantedBy=multi-user.target
   ```

---

## 🤝 贡献指南

我们欢迎所有形式的贡献！

### 提交 Issue

- 使用清晰的标题描述问题
- 提供复现步骤和环境信息
- 贴上相关的错误日志

### 提交 Pull Request

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'feat: 添加某个特性'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 创建 Pull Request

### 代码规范

- 遵循 PEP 8 Python 代码规范
- 使用 TypeScript 严格模式
- 添加必要的注释和文档
- 确保测试通过

---

## 📄 开源协议

本项目采用 [MIT License](LICENSE) 开源协议。

```
MIT License

Copyright (c) 2026 SitePulse

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

## 🙏 致谢

- [FastAPI](https://fastapi.tiangolo.com/) - 高性能Web框架
- [React](https://react.dev/) - 前端UI库
- [Tailwind CSS](https://tailwindcss.com/) - CSS框架
- [Scrapling](https://github.com/D4Vinci/Scrapling) - 灵感来源

---

<p align="center">
  Made with ❤️ by SitePulse Team
</p>

<p align="center">
  <a href="https://github.com/gitstq/SitePulse">⭐ Star us on GitHub</a>
</p>
