"""
SitePulse - Database Models
智能网站监控平台数据模型
"""

from datetime import datetime
from typing import Optional, List
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, Text, ForeignKey, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
import json

Base = declarative_base()


class Monitor(Base):
    """监控目标模型"""
    __tablename__ = "monitors"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    url = Column(String(2048), nullable=False)
    method = Column(String(10), default="GET")
    interval = Column(Integer, default=60)  # 检测间隔（秒）
    timeout = Column(Integer, default=30)   # 超时时间（秒）
    expected_status = Column(Integer, default=200)
    headers = Column(JSON, default=dict)
    body = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 告警配置
    notify_on_down = Column(Boolean, default=True)
    notify_on_recovery = Column(Boolean, default=True)
    consecutive_failures = Column(Integer, default=1)  # 连续失败次数才告警
    
    # 关系
    checks = relationship("Check", back_populates="monitor", cascade="all, delete-orphan")
    alerts = relationship("Alert", back_populates="monitor", cascade="all, delete-orphan")
    
    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "url": self.url,
            "method": self.method,
            "interval": self.interval,
            "timeout": self.timeout,
            "expected_status": self.expected_status,
            "headers": self.headers,
            "body": self.body,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "notify_on_down": self.notify_on_down,
            "notify_on_recovery": self.notify_on_recovery,
            "consecutive_failures": self.consecutive_failures,
        }


class Check(Base):
    """检测结果模型"""
    __tablename__ = "checks"
    
    id = Column(Integer, primary_key=True, index=True)
    monitor_id = Column(Integer, ForeignKey("monitors.id"), nullable=False)
    status = Column(String(20), nullable=False)  # up, down, slow
    response_time = Column(Float)  # 响应时间（毫秒）
    status_code = Column(Integer)
    error_message = Column(Text)
    checked_at = Column(DateTime, default=datetime.utcnow)
    
    # 详细响应信息
    response_headers = Column(JSON)
    response_body_snippet = Column(Text)
    dns_time = Column(Float)
    connect_time = Column(Float)
    ssl_time = Column(Float)
    
    monitor = relationship("Monitor", back_populates="checks")
    
    def to_dict(self):
        return {
            "id": self.id,
            "monitor_id": self.monitor_id,
            "status": self.status,
            "response_time": self.response_time,
            "status_code": self.status_code,
            "error_message": self.error_message,
            "checked_at": self.checked_at.isoformat() if self.checked_at else None,
            "response_headers": self.response_headers,
            "response_body_snippet": self.response_body_snippet,
            "dns_time": self.dns_time,
            "connect_time": self.connect_time,
            "ssl_time": self.ssl_time,
        }


class Alert(Base):
    """告警记录模型"""
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    monitor_id = Column(Integer, ForeignKey("monitors.id"), nullable=False)
    alert_type = Column(String(50), nullable=False)  # down, recovery, slow
    message = Column(Text, nullable=False)
    sent_at = Column(DateTime, default=datetime.utcnow)
    channel = Column(String(50))  # webhook, email, dingtalk, wechat
    is_sent = Column(Boolean, default=False)
    error_info = Column(Text)
    
    monitor = relationship("Monitor", back_populates="alerts")
    
    def to_dict(self):
        return {
            "id": self.id,
            "monitor_id": self.monitor_id,
            "alert_type": self.alert_type,
            "message": self.message,
            "sent_at": self.sent_at.isoformat() if self.sent_at else None,
            "channel": self.channel,
            "is_sent": self.is_sent,
            "error_info": self.error_info,
        }


class NotificationChannel(Base):
    """通知渠道配置模型"""
    __tablename__ = "notification_channels"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    channel_type = Column(String(50), nullable=False)  # webhook, email, dingtalk, wechat
    config = Column(JSON, default=dict)  # 渠道特定配置
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "channel_type": self.channel_type,
            "config": self.config,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class SystemStats(Base):
    """系统统计模型"""
    __tablename__ = "system_stats"
    
    id = Column(Integer, primary_key=True, index=True)
    total_monitors = Column(Integer, default=0)
    active_monitors = Column(Integer, default=0)
    total_checks = Column(Integer, default=0)
    uptime_percentage = Column(Float, default=100.0)
    avg_response_time = Column(Float, default=0.0)
    recorded_at = Column(DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            "id": self.id,
            "total_monitors": self.total_monitors,
            "active_monitors": self.active_monitors,
            "total_checks": self.total_checks,
            "uptime_percentage": self.uptime_percentage,
            "avg_response_time": self.avg_response_time,
            "recorded_at": self.recorded_at.isoformat() if self.recorded_at else None,
        }


# 数据库初始化
def init_db(database_url: str = "sqlite:///./sitepulse.db"):
    """初始化数据库"""
    engine = create_engine(database_url, connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    return engine


def get_session_maker(engine):
    """获取会话工厂"""
    return sessionmaker(autocommit=False, autoflush=False, bind=engine)
