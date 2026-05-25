# SitePulse 🌐

<p align="center">
  <img src="https://img.shields.io/badge/版本-1.0.0-blue.svg" alt="版本">
  <img src="https://img.shields.io/badge/授權-MIT-green.svg" alt="授權">
  <img src="https://img.shields.io/badge/Python-3.8+-blue.svg" alt="Python">
  <img src="https://img.shields.io/badge/React-18+-61DAFB.svg" alt="React">
</p>

<p align="center">
  <b>智能網站監控與可用性檢測平台</b>
</p>

<p align="center">
  <a href="README.zh-CN.md">简体中文</a> |
  <a href="README.zh-TW.md">繁體中文</a> |
  <a href="README.md">English</a>
</p>

---

## 🎉 專案介紹

**SitePulse** 是一個開源的智能網站監控與可用性檢測平台，專為開發者和維運團隊設計。它能夠即時監控您的網站狀態，及時發現故障並發送告警通知，幫助您保障服務的穩定性和可用性。

### 靈感來源

本專案靈感來源於 GitHub Trending 上的 [Scrapling](https://github.com/D4Vinci/Scrapling) 專案，借鑑了其自適應和輕量級的設計理念，但專注於網站監控領域，提供更專業的可用性檢測解決方案。

### 自研差異化亮點

- 🚀 **零配置開箱即用** - 無需複雜配置，一鍵啟動即可使用
- 🌐 **中國大陸網路優化** - 針對國內網路環境進行特殊優化
- 📱 **響應式設計** - 完美支援桌面端和行動端訪問
- 🔔 **多通道告警** - 支援 Webhook、釘釘、企業微信等多種通知方式
- 📊 **可視化Dashboard** - 直觀的數據展示和趨勢分析

---

## ✨ 核心特性

### 🎯 智能監控
- **多協議支援** - HTTP/HTTPS 網站監控
- **靈活配置** - 自定義檢測間隔、超時時間、期望狀態碼
- **智能告警** - 連續失敗檢測，避免誤報
- **歷史趨勢** - 24小時響應時間趨勢圖表

### 🔔 告警通知
- **Webhook** - 支援自定義 Webhook 回調
- **釘釘** - 釘釘機器人告警通知
- **企業微信** - 企業微信機器人告警
- **恢復通知** - 網站恢復時自動通知

### 📊 數據可視化
- **即時監控** - 即時查看所有監控任務狀態
- **統計報表** - 可用率、平均響應時間等關鍵指標
- **歷史記錄** - 完整的檢測歷史和告警記錄
- **趨勢分析** - 響應時間趨勢圖表

### 🛠️ 技術特性
- **輕量級** - 單文件可執行程序，無需依賴
- **跨平台** - 支援 Windows、macOS、Linux
- **高效能** - 異步檢測引擎，支援大規模監控
- **易擴展** - 模塊化設計，易於二次開發

---

## 🚀 快速開始

### 環境要求

- Python 3.8+
- Node.js 16+ (開發模式)
- 現代瀏覽器 (Chrome/Firefox/Edge/Safari)

### 安裝步驟

#### 方式一：使用可執行文件 (推薦)

1. 從 [Releases](https://github.com/gitstq/SitePulse/releases) 頁面下載對應平台的可執行文件
2. 解壓並運行啟動腳本
3. 瀏覽器會自動打開 http://localhost:8000

#### 方式二：原始碼運行

```bash
# 克隆倉庫
git clone https://github.com/gitstq/SitePulse.git
cd SitePulse

# 安裝後端依賴
pip install -r backend/requirements.txt

# 安裝前端依賴並構建
cd frontend
npm install
npm run build
cd ..

# 啟動服務
python scripts/start.py --open
```

#### 方式三：開發模式

```bash
# 同時啟動後端和前端開發伺服器
python scripts/start.py --dev --open
```

---

## 📖 詳細使用指南

### 添加監控任務

1. 點擊"監控任務"頁面右上角的"添加監控"按鈕
2. 填寫監控資訊：
   - **名稱** - 監控任務的名稱（如：公司官網）
   - **URL** - 要監控的網站地址
   - **請求方法** - GET/POST/PUT/DELETE 等
   - **檢測間隔** - 檢測頻率（秒）
   - **超時時間** - 請求超時時間（秒）
   - **期望狀態碼** - 預期的 HTTP 狀態碼
3. 配置告警通知（可選）
4. 點擊"保存"

### 配置告警通知

1. 進入"設置"頁面
2. 點擊"添加渠道"
3. 選擇通知類型並填寫配置：
   - **Webhook** - 填寫 Webhook URL
   - **釘釘** - 填寫釘釘機器人 Webhook 和金鑰
   - **企業微信** - 填寫企業微信機器人 Webhook
4. 點擊"測試"驗證配置
5. 在監控任務中啟用告警

### 查看監控數據

- **儀表板** - 查看所有監控任務的整體狀態和統計數據
- **監控任務** - 管理所有監控任務，查看詳細狀態
- **告警記錄** - 查看歷史告警通知

---

## 💡 設計思路與迭代規劃

### 技術選型原因

| 技術 | 選型原因 |
|------|---------|
| **FastAPI** | 高效能異步Web框架，自動生成API文檔 |
| **React** | 組件化開發，生態豐富，效能優秀 |
| **Tailwind CSS** | 實用優先的CSS框架，快速構建界面 |
| **SQLAlchemy** | Python最流行的ORM，支援多種數據庫 |
| **APScheduler** | 強大的任務調度庫，支援多種觸發器 |

### 後續功能迭代計劃

#### v1.1.0 (計劃中)
- [ ] 郵件告警支援
- [ ] 監控任務分組管理
- [ ] 自定義請求頭
- [ ] SSL證書過期監控

#### v1.2.0 (計劃中)
- [ ] 多用戶支援
- [ ] API金鑰管理
- [ ] 數據導出功能
- [ ] 效能優化

#### v2.0.0 (規劃中)
- [ ] 分佈式監控節點
- [ ] 全球監控點
- [ ] 高級數據分析
- [ ] 行動端App

### 社區貢獻方向

- 🌐 更多通知渠道支援
- 🌍 多語言界面支援
- 📊 更多圖表類型
- 🔌 插件系統

---

## 📦 打包與部署指南

### 構建可執行文件

```bash
# 運行打包腳本
python scripts/build.py

# 輸出目錄: dist/
# - SitePulse (或 SitePulse.exe)
# - 啟動腳本 (start.sh / 啟動.bat)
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
# 構建鏡像
docker build -t sitepulse .

# 運行容器
docker run -d -p 8000:8000 -v $(pwd)/data:/app/data sitepulse
```

### 生產環境部署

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

3. **使用 systemd 服務**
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

## 🤝 貢獻指南

我們歡迎所有形式的貢獻！

### 提交 Issue

- 使用清晰的標題描述問題
- 提供復現步驟和環境資訊
- 貼上相關的錯誤日誌

### 提交 Pull Request

1. Fork 本倉庫
2. 創建特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'feat: 添加某個特性'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 創建 Pull Request

### 代碼規範

- 遵循 PEP 8 Python 代碼規範
- 使用 TypeScript 嚴格模式
- 添加必要的註釋和文檔
- 確保測試通過

---

## 📄 開源協議

本專案採用 [MIT License](LICENSE) 開源協議。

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

## 🙏 致謝

- [FastAPI](https://fastapi.tiangolo.com/) - 高效能Web框架
- [React](https://react.dev/) - 前端UI庫
- [Tailwind CSS](https://tailwindcss.com/) - CSS框架
- [Scrapling](https://github.com/D4Vinci/Scrapling) - 靈感來源

---

<p align="center">
  Made with ❤️ by SitePulse Team
</p>

<p align="center">
  <a href="https://github.com/gitstq/SitePulse">⭐ 在 GitHub 上給我們 Star</a>
</p>
