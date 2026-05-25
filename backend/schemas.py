"""
SitePulse - Pydantic Schemas
API数据模型定义
"""

from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, HttpUrl
from enum import Enum


class MonitorStatus(str, Enum):
    """监控状态枚举"""
    UP = "up"
    DOWN = "down"
    SLOW = "slow"
    UNKNOWN = "unknown"


class AlertType(str, Enum):
    """告警类型枚举"""
    DOWN = "down"
    RECOVERY = "recovery"
    SLOW = "slow"


class ChannelType(str, Enum):
    """通知渠道类型枚举"""
    WEBHOOK = "webhook"
    EMAIL = "email"
    DINGTALK = "dingtalk"
    WECHAT = "wechat"


# ==================== Monitor Schemas ====================

class MonitorBase(BaseModel):
    """监控基础模型"""
    name: str = Field(..., min_length=1, max_length=255, description="监控名称")
    url: str = Field(..., min_length=1, max_length=2048, description="监控URL")
    method: str = Field(default="GET", pattern="^(GET|POST|PUT|DELETE|HEAD|OPTIONS|PATCH)$")
    interval: int = Field(default=60, ge=10, le=86400, description="检测间隔（秒）")
    timeout: int = Field(default=30, ge=1, le=300, description="超时时间（秒）")
    expected_status: int = Field(default=200, ge=100, le=599, description="期望状态码")
    headers: Optional[Dict[str, str]] = Field(default={}, description="请求头")
    body: Optional[str] = Field(default=None, description="请求体")
    is_active: bool = Field(default=True, description="是否激活")
    notify_on_down: bool = Field(default=True, description="下线时通知")
    notify_on_recovery: bool = Field(default=True, description="恢复时通知")
    consecutive_failures: int = Field(default=1, ge=1, le=10, description="连续失败次数才告警")


class MonitorCreate(MonitorBase):
    """创建监控请求模型"""
    pass


class MonitorUpdate(BaseModel):
    """更新监控请求模型"""
    name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    url: Optional[str] = Field(default=None, min_length=1, max_length=2048)
    method: Optional[str] = Field(default=None, pattern="^(GET|POST|PUT|DELETE|HEAD|OPTIONS|PATCH)$")
    interval: Optional[int] = Field(default=None, ge=10, le=86400)
    timeout: Optional[int] = Field(default=None, ge=1, le=300)
    expected_status: Optional[int] = Field(default=None, ge=100, le=599)
    headers: Optional[Dict[str, str]] = None
    body: Optional[str] = None
    is_active: Optional[bool] = None
    notify_on_down: Optional[bool] = None
    notify_on_recovery: Optional[bool] = None
    consecutive_failures: Optional[int] = Field(default=None, ge=1, le=10)


class MonitorResponse(MonitorBase):
    """监控响应模型"""
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class MonitorWithStats(MonitorResponse):
    """带统计信息的监控模型"""
    last_check: Optional[datetime] = None
    last_status: Optional[str] = None
    avg_response_time: float = 0.0
    uptime_percentage: float = 100.0
    total_checks: int = 0
    failure_count: int = 0


# ==================== Check Schemas ====================

class CheckBase(BaseModel):
    """检测基础模型"""
    status: MonitorStatus
    response_time: Optional[float] = None
    status_code: Optional[int] = None
    error_message: Optional[str] = None


class CheckCreate(CheckBase):
    """创建检测记录请求模型"""
    monitor_id: int
    response_headers: Optional[Dict[str, str]] = None
    response_body_snippet: Optional[str] = None
    dns_time: Optional[float] = None
    connect_time: Optional[float] = None
    ssl_time: Optional[float] = None


class CheckResponse(CheckBase):
    """检测记录响应模型"""
    id: int
    monitor_id: int
    checked_at: datetime
    response_headers: Optional[Dict[str, str]] = None
    response_body_snippet: Optional[str] = None
    dns_time: Optional[float] = None
    connect_time: Optional[float] = None
    ssl_time: Optional[float] = None
    
    class Config:
        from_attributes = True


class CheckHistory(BaseModel):
    """检测历史查询模型"""
    monitor_id: int
    hours: int = Field(default=24, ge=1, le=720)


# ==================== Alert Schemas ====================

class AlertBase(BaseModel):
    """告警基础模型"""
    alert_type: AlertType
    message: str
    channel: Optional[str] = None


class AlertCreate(AlertBase):
    """创建告警请求模型"""
    monitor_id: int


class AlertResponse(AlertBase):
    """告警响应模型"""
    id: int
    monitor_id: int
    sent_at: datetime
    is_sent: bool
    error_info: Optional[str] = None
    
    class Config:
        from_attributes = True


# ==================== Notification Channel Schemas ====================

class NotificationChannelBase(BaseModel):
    """通知渠道基础模型"""
    name: str = Field(..., min_length=1, max_length=100)
    channel_type: ChannelType
    config: Dict[str, Any] = Field(default={})
    is_active: bool = True


class NotificationChannelCreate(NotificationChannelBase):
    """创建通知渠道请求模型"""
    pass


class NotificationChannelUpdate(BaseModel):
    """更新通知渠道请求模型"""
    name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    config: Optional[Dict[str, Any]] = None
    is_active: Optional[bool] = None


class NotificationChannelResponse(NotificationChannelBase):
    """通知渠道响应模型"""
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# ==================== Dashboard Schemas ====================

class DashboardStats(BaseModel):
    """仪表盘统计数据"""
    total_monitors: int
    active_monitors: int
    up_monitors: int
    down_monitors: int
    slow_monitors: int
    uptime_percentage: float
    avg_response_time: float
    total_checks_24h: int
    alerts_24h: int


class MonitorStatusOverview(BaseModel):
    """监控状态概览"""
    id: int
    name: str
    url: str
    status: str
    last_check: Optional[datetime]
    response_time: Optional[float]
    uptime_24h: float


class DashboardData(BaseModel):
    """仪表盘数据"""
    stats: DashboardStats
    monitors: List[MonitorStatusOverview]
    recent_alerts: List[AlertResponse]
    response_time_chart: List[Dict[str, Any]]
    status_distribution: Dict[str, int]


# ==================== System Schemas ====================

class SystemInfo(BaseModel):
    """系统信息"""
    version: str
    uptime: float
    db_size: int
    monitors_count: int
    checks_count: int
    alerts_count: int


class HealthCheck(BaseModel):
    """健康检查响应"""
    status: str
    timestamp: datetime
    version: str


# ==================== WebSocket Schemas ====================

class WSMessage(BaseModel):
    """WebSocket消息"""
    type: str
    data: Dict[str, Any]
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class CheckResultEvent(BaseModel):
    """检测结果事件"""
    monitor_id: int
    monitor_name: str
    status: MonitorStatus
    response_time: Optional[float]
    status_code: Optional[int]
    checked_at: datetime


class AlertEvent(BaseModel):
    """告警事件"""
    monitor_id: int
    monitor_name: str
    alert_type: AlertType
    message: str
    sent_at: datetime
