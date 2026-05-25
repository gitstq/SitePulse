"""
SitePulse - Main Application
FastAPI主应用入口
"""

import os
import asyncio
from contextlib import asynccontextmanager
from datetime import datetime, timedelta
from typing import List, Optional

from fastapi import FastAPI, Depends, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from sqlalchemy.orm import Session, sessionmaker
import uvicorn

from models import init_db, get_session_maker, Monitor, Check, Alert, NotificationChannel, SystemStats
from schemas import (
    MonitorCreate, MonitorUpdate, MonitorResponse, MonitorWithStats,
    CheckResponse, CheckHistory,
    AlertResponse,
    NotificationChannelCreate, NotificationChannelUpdate, NotificationChannelResponse,
    DashboardStats, DashboardData, MonitorStatusOverview,
    SystemInfo, HealthCheck,
    WSMessage, CheckResultEvent, AlertEvent
)
from monitor_service import MonitorService

# 全局变量
database_url = os.getenv("DATABASE_URL", "sqlite:///./sitepulse.db")
engine = init_db(database_url)
SessionLocal = get_session_maker(engine)
monitor_service: Optional[MonitorService] = None

# WebSocket连接管理器
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        
    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            
    async def broadcast(self, message: dict):
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                disconnected.append(connection)
        
        # 清理断开的连接
        for conn in disconnected:
            self.disconnect(conn)

manager = ConnectionManager()

# 依赖项
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# 生命周期管理
@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    global monitor_service
    
    # 启动时
    db = SessionLocal()
    monitor_service = MonitorService(db)
    monitor_service.start()
    
    yield
    
    # 关闭时
    if monitor_service:
        monitor_service.stop()
    db.close()

# 创建FastAPI应用
app = FastAPI(
    title="SitePulse API",
    description="智能网站监控与可用性检测平台",
    version="1.0.0",
    lifespan=lifespan
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==================== Monitor APIs ====================

@app.get("/api/monitors", response_model=List[MonitorWithStats])
def get_monitors(db: Session = Depends(get_db)):
    """获取所有监控任务"""
    monitors = db.query(Monitor).all()
    result = []
    
    for monitor in monitors:
        # 获取最新检测
        last_check = db.query(Check).filter(
            Check.monitor_id == monitor.id
        ).order_by(Check.checked_at.desc()).first()
        
        # 获取24小时统计
        stats = monitor_service.get_monitor_stats(monitor.id, 24) if monitor_service else {}
        
        monitor_dict = monitor.to_dict()
        monitor_dict.update({
            "last_check": last_check.checked_at if last_check else None,
            "last_status": last_check.status if last_check else None,
            "avg_response_time": stats.get("avg_response_time", 0.0),
            "uptime_percentage": stats.get("uptime_percentage", 100.0),
            "total_checks": stats.get("total_checks", 0),
            "failure_count": stats.get("down_count", 0),
        })
        result.append(monitor_dict)
        
    return result

@app.post("/api/monitors", response_model=MonitorResponse)
def create_monitor(monitor: MonitorCreate, db: Session = Depends(get_db)):
    """创建监控任务"""
    db_monitor = Monitor(**monitor.model_dump())
    db.add(db_monitor)
    db.commit()
    db.refresh(db_monitor)
    
    # 添加到监控服务
    if monitor_service:
        monitor_service.add_monitor(db_monitor)
        
    return db_monitor

@app.get("/api/monitors/{monitor_id}", response_model=MonitorWithStats)
def get_monitor(monitor_id: int, db: Session = Depends(get_db)):
    """获取单个监控任务详情"""
    monitor = db.query(Monitor).filter(Monitor.id == monitor_id).first()
    if not monitor:
        raise HTTPException(status_code=404, detail="监控任务不存在")
        
    last_check = db.query(Check).filter(
        Check.monitor_id == monitor.id
    ).order_by(Check.checked_at.desc()).first()
    
    stats = monitor_service.get_monitor_stats(monitor.id, 24) if monitor_service else {}
    
    monitor_dict = monitor.to_dict()
    monitor_dict.update({
        "last_check": last_check.checked_at if last_check else None,
        "last_status": last_check.status if last_check else None,
        "avg_response_time": stats.get("avg_response_time", 0.0),
        "uptime_percentage": stats.get("uptime_percentage", 100.0),
        "total_checks": stats.get("total_checks", 0),
        "failure_count": stats.get("down_count", 0),
    })
    
    return monitor_dict

@app.put("/api/monitors/{monitor_id}", response_model=MonitorResponse)
def update_monitor(monitor_id: int, monitor_update: MonitorUpdate, db: Session = Depends(get_db)):
    """更新监控任务"""
    monitor = db.query(Monitor).filter(Monitor.id == monitor_id).first()
    if not monitor:
        raise HTTPException(status_code=404, detail="监控任务不存在")
        
    update_data = monitor_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(monitor, key, value)
        
    db.commit()
    db.refresh(monitor)
    
    # 更新监控服务
    if monitor_service:
        monitor_service.update_monitor(monitor)
        
    return monitor

@app.delete("/api/monitors/{monitor_id}")
def delete_monitor(monitor_id: int, db: Session = Depends(get_db)):
    """删除监控任务"""
    monitor = db.query(Monitor).filter(Monitor.id == monitor_id).first()
    if not monitor:
        raise HTTPException(status_code=404, detail="监控任务不存在")
        
    # 从监控服务移除
    if monitor_service:
        monitor_service.remove_monitor(monitor_id)
        
    db.delete(monitor)
    db.commit()
    
    return {"message": "监控任务已删除"}

# ==================== Check APIs ====================

@app.get("/api/monitors/{monitor_id}/checks", response_model=List[CheckResponse])
def get_monitor_checks(
    monitor_id: int, 
    hours: int = 24,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """获取监控任务的检测历史"""
    since = datetime.utcnow() - timedelta(hours=hours)
    
    checks = db.query(Check).filter(
        Check.monitor_id == monitor_id,
        Check.checked_at >= since
    ).order_by(Check.checked_at.desc()).limit(limit).all()
    
    return checks

# ==================== Alert APIs ====================

@app.get("/api/alerts", response_model=List[AlertResponse])
def get_alerts(
    monitor_id: Optional[int] = None,
    hours: int = 24,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """获取告警记录"""
    since = datetime.utcnow() - timedelta(hours=hours)
    
    query = db.query(Alert).filter(Alert.sent_at >= since)
    
    if monitor_id:
        query = query.filter(Alert.monitor_id == monitor_id)
        
    alerts = query.order_by(Alert.sent_at.desc()).limit(limit).all()
    return alerts

# ==================== Notification Channel APIs ====================

@app.get("/api/channels", response_model=List[NotificationChannelResponse])
def get_channels(db: Session = Depends(get_db)):
    """获取所有通知渠道"""
    channels = db.query(NotificationChannel).all()
    return channels

@app.post("/api/channels", response_model=NotificationChannelResponse)
def create_channel(channel: NotificationChannelCreate, db: Session = Depends(get_db)):
    """创建通知渠道"""
    db_channel = NotificationChannel(**channel.model_dump())
    db.add(db_channel)
    db.commit()
    db.refresh(db_channel)
    return db_channel

@app.put("/api/channels/{channel_id}", response_model=NotificationChannelResponse)
def update_channel(channel_id: int, channel_update: NotificationChannelUpdate, db: Session = Depends(get_db)):
    """更新通知渠道"""
    channel = db.query(NotificationChannel).filter(NotificationChannel.id == channel_id).first()
    if not channel:
        raise HTTPException(status_code=404, detail="通知渠道不存在")
        
    update_data = channel_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(channel, key, value)
        
    db.commit()
    db.refresh(channel)
    return channel

@app.delete("/api/channels/{channel_id}")
def delete_channel(channel_id: int, db: Session = Depends(get_db)):
    """删除通知渠道"""
    channel = db.query(NotificationChannel).filter(NotificationChannel.id == channel_id).first()
    if not channel:
        raise HTTPException(status_code=404, detail="通知渠道不存在")
        
    db.delete(channel)
    db.commit()
    return {"message": "通知渠道已删除"}

@app.post("/api/channels/{channel_id}/test")
def test_channel(channel_id: int, db: Session = Depends(get_db)):
    """测试通知渠道"""
    channel = db.query(NotificationChannel).filter(NotificationChannel.id == channel_id).first()
    if not channel:
        raise HTTPException(status_code=404, detail="通知渠道不存在")
        
    from notification_service import NotificationService
    service = NotificationService(db)
    result = service.test_channel(channel)
    
    return result

# ==================== Dashboard APIs ====================

@app.get("/api/dashboard", response_model=DashboardData)
def get_dashboard(db: Session = Depends(get_db)):
    """获取仪表盘数据"""
    # 基础统计
    total_monitors = db.query(Monitor).count()
    active_monitors = db.query(Monitor).filter(Monitor.is_active == True).count()
    
    # 24小时统计
    since = datetime.utcnow() - timedelta(hours=24)
    checks_24h = db.query(Check).filter(Check.checked_at >= since).all()
    alerts_24h = db.query(Alert).filter(Alert.sent_at >= since).count()
    
    up_count = sum(1 for c in checks_24h if c.status == "up")
    down_count = sum(1 for c in checks_24h if c.status == "down")
    slow_count = sum(1 for c in checks_24h if c.status == "slow")
    
    total_checks = len(checks_24h)
    uptime_percentage = round((up_count / total_checks) * 100, 2) if total_checks > 0 else 100.0
    
    response_times = [c.response_time for c in checks_24h if c.response_time]
    avg_response_time = round(sum(response_times) / len(response_times), 2) if response_times else 0.0
    
    # 监控概览
    monitors_overview = []
    for monitor in db.query(Monitor).all():
        last_check = db.query(Check).filter(
            Check.monitor_id == monitor.id
        ).order_by(Check.checked_at.desc()).first()
        
        # 计算24小时uptime
        monitor_checks = [c for c in checks_24h if c.monitor_id == monitor.id]
        if monitor_checks:
            monitor_up = sum(1 for c in monitor_checks if c.status == "up")
            monitor_uptime = round((monitor_up / len(monitor_checks)) * 100, 2)
        else:
            monitor_uptime = 100.0
            
        monitors_overview.append(MonitorStatusOverview(
            id=monitor.id,
            name=monitor.name,
            url=monitor.url,
            status=last_check.status if last_check else "unknown",
            last_check=last_check.checked_at if last_check else None,
            response_time=last_check.response_time if last_check else None,
            uptime_24h=monitor_uptime
        ))
    
    # 最近告警
    recent_alerts = db.query(Alert).order_by(Alert.sent_at.desc()).limit(10).all()
    
    # 响应时间图表数据（按小时聚合）
    chart_data = []
    for i in range(24):
        hour_start = datetime.utcnow() - timedelta(hours=i+1)
        hour_end = datetime.utcnow() - timedelta(hours=i)
        
        hour_checks = [c for c in checks_24h if hour_start <= c.checked_at < hour_end]
        if hour_checks:
            hour_times = [c.response_time for c in hour_checks if c.response_time]
            avg_time = sum(hour_times) / len(hour_times) if hour_times else 0
            chart_data.append({
                "hour": hour_end.strftime("%H:00"),
                "avg_response_time": round(avg_time, 2)
            })
    
    chart_data.reverse()
    
    stats = DashboardStats(
        total_monitors=total_monitors,
        active_monitors=active_monitors,
        up_monitors=sum(1 for m in monitors_overview if m.status == "up"),
        down_monitors=sum(1 for m in monitors_overview if m.status == "down"),
        slow_monitors=sum(1 for m in monitors_overview if m.status == "slow"),
        uptime_percentage=uptime_percentage,
        avg_response_time=avg_response_time,
        total_checks_24h=total_checks,
        alerts_24h=alerts_24h
    )
    
    return DashboardData(
        stats=stats,
        monitors=monitors_overview,
        recent_alerts=recent_alerts,
        response_time_chart=chart_data,
        status_distribution={
            "up": up_count,
            "down": down_count,
            "slow": slow_count
        }
    )

# ==================== System APIs ====================

@app.get("/api/health", response_model=HealthCheck)
def health_check():
    """健康检查"""
    return HealthCheck(
        status="healthy",
        timestamp=datetime.utcnow(),
        version="1.0.0"
    )

@app.get("/api/info", response_model=SystemInfo)
def system_info(db: Session = Depends(get_db)):
    """系统信息"""
    import psutil
    import os
    
    # 获取数据库文件大小
    db_size = 0
    if database_url.startswith("sqlite"):
        db_path = database_url.replace("sqlite:///", "")
        if os.path.exists(db_path):
            db_size = os.path.getsize(db_path)
    
    return SystemInfo(
        version="1.0.0",
        uptime=psutil.boot_time(),
        db_size=db_size,
        monitors_count=db.query(Monitor).count(),
        checks_count=db.query(Check).count(),
        alerts_count=db.query(Alert).count()
    )

# ==================== WebSocket ====================

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket实时数据推送"""
    await manager.connect(websocket)
    try:
        while True:
            # 接收心跳
            data = await websocket.receive_text()
            message = json.loads(data)
            
            if message.get("type") == "ping":
                await websocket.send_json({"type": "pong", "timestamp": datetime.utcnow().isoformat()})
                
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        manager.disconnect(websocket)

# ==================== Static Files ====================

# 挂载静态文件
if os.path.exists("../frontend/dist"):
    app.mount("/", StaticFiles(directory="../frontend/dist", html=True), name="static")

@app.get("/", response_class=HTMLResponse)
def read_root():
    """根路径返回前端页面"""
    if os.path.exists("../frontend/dist/index.html"):
        return FileResponse("../frontend/dist/index.html")
    return HTMLResponse(content="<h1>SitePulse API Server</h1><p>Frontend not built yet.</p>")


if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
