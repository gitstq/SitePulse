"""
SitePulse - Monitor Service
核心监控服务实现
"""

import asyncio
import time
import logging
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from dataclasses import dataclass

import httpx
from sqlalchemy.orm import Session
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger

from models import Monitor, Check, Alert, NotificationChannel
from schemas import MonitorStatus, AlertType, CheckCreate
from notification_service import NotificationService

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class CheckResult:
    """检测结果数据类"""
    status: str
    response_time: Optional[float]
    status_code: Optional[int]
    error_message: Optional[str]
    dns_time: Optional[float] = None
    connect_time: Optional[float] = None
    ssl_time: Optional[float] = None
    response_headers: Optional[Dict] = None
    response_body_snippet: Optional[str] = None


class MonitorService:
    """监控服务类"""
    
    def __init__(self, db_session: Session):
        self.db = db_session
        self.scheduler = AsyncIOScheduler()
        self.notification_service = NotificationService(db_session)
        self._monitor_jobs: Dict[int, str] = {}  # monitor_id -> job_id
        
    def start(self):
        """启动监控服务"""
        self.scheduler.start()
        self._load_active_monitors()
        logger.info("✅ 监控服务已启动")
        
    def stop(self):
        """停止监控服务"""
        self.scheduler.shutdown()
        logger.info("🛑 监控服务已停止")
        
    def _load_active_monitors(self):
        """加载所有激活的监控任务"""
        monitors = self.db.query(Monitor).filter(Monitor.is_active == True).all()
        for monitor in monitors:
            self._schedule_monitor(monitor)
        logger.info(f"📊 已加载 {len(monitors)} 个监控任务")
        
    def _schedule_monitor(self, monitor: Monitor):
        """调度监控任务"""
        job_id = f"monitor_{monitor.id}"
        
        # 如果已存在，先移除
        if monitor.id in self._monitor_jobs:
            try:
                self.scheduler.remove_job(self._monitor_jobs[monitor.id])
            except:
                pass
                
        # 添加新任务
        job = self.scheduler.add_job(
            self._check_monitor,
            trigger=IntervalTrigger(seconds=monitor.interval),
            id=job_id,
            args=[monitor.id],
            replace_existing=True,
            max_instances=1
        )
        
        self._monitor_jobs[monitor.id] = job_id
        logger.info(f"⏰ 已调度监控: {monitor.name} (每 {monitor.interval} 秒)")
        
    def add_monitor(self, monitor: Monitor):
        """添加新的监控任务"""
        if monitor.is_active:
            self._schedule_monitor(monitor)
            
    def remove_monitor(self, monitor_id: int):
        """移除监控任务"""
        if monitor_id in self._monitor_jobs:
            try:
                self.scheduler.remove_job(self._monitor_jobs[monitor_id])
                del self._monitor_jobs[monitor_id]
                logger.info(f"🗑️ 已移除监控任务: {monitor_id}")
            except Exception as e:
                logger.error(f"移除监控任务失败: {e}")
                
    def update_monitor(self, monitor: Monitor):
        """更新监控任务"""
        self.remove_monitor(monitor.id)
        if monitor.is_active:
            self._schedule_monitor(monitor)
            
    async def _check_monitor(self, monitor_id: int):
        """执行监控检测"""
        # 创建新的数据库会话
        from models import get_session_maker, init_db
        engine = init_db()
        SessionLocal = get_session_maker(engine)
        db = SessionLocal()
        
        try:
            monitor = db.query(Monitor).filter(Monitor.id == monitor_id).first()
            if not monitor or not monitor.is_active:
                return
                
            logger.debug(f"🔍 开始检测: {monitor.name} ({monitor.url})")
            
            # 执行检测
            result = await self._perform_check(monitor)
            
            # 保存检测结果
            check = Check(
                monitor_id=monitor.id,
                status=result.status,
                response_time=result.response_time,
                status_code=result.status_code,
                error_message=result.error_message,
                response_headers=result.response_headers,
                response_body_snippet=result.response_body_snippet,
                dns_time=result.dns_time,
                connect_time=result.connect_time,
                ssl_time=result.ssl_time,
            )
            db.add(check)
            db.commit()
            
            # 检查是否需要告警
            await self._check_alerts(db, monitor, result)
            
            logger.debug(f"✅ 检测完成: {monitor.name} - {result.status}")
            
        except Exception as e:
            logger.error(f"❌ 监控检测失败: {e}")
        finally:
            db.close()
            
    async def _perform_check(self, monitor: Monitor) -> CheckResult:
        """执行HTTP检测"""
        start_time = time.time()
        
        try:
            # 准备请求
            headers = monitor.headers or {}
            headers.setdefault("User-Agent", "SitePulse/1.0 Monitoring Bot")
            
            async with httpx.AsyncClient(
                timeout=monitor.timeout,
                follow_redirects=True,
                verify=True
            ) as client:
                
                # 记录各阶段时间
                dns_start = time.time()
                
                response = await client.request(
                    method=monitor.method,
                    url=monitor.url,
                    headers=headers,
                    content=monitor.body if monitor.body else None
                )
                
                total_time = (time.time() - start_time) * 1000  # 转换为毫秒
                
                # 判断状态
                if response.status_code == monitor.expected_status:
                    status = MonitorStatus.UP
                else:
                    status = MonitorStatus.DOWN
                    
                # 如果响应时间超过3秒，标记为慢
                if total_time > 3000 and status == MonitorStatus.UP:
                    status = MonitorStatus.SLOW
                    
                # 截取响应体片段
                body_snippet = None
                try:
                    body_text = response.text[:1000]  # 最多1000字符
                    body_snippet = body_text
                except:
                    pass
                    
                return CheckResult(
                    status=status.value,
                    response_time=round(total_time, 2),
                    status_code=response.status_code,
                    error_message=None,
                    response_headers=dict(response.headers),
                    response_body_snippet=body_snippet
                )
                
        except httpx.TimeoutException:
            return CheckResult(
                status=MonitorStatus.DOWN.value,
                response_time=round((time.time() - start_time) * 1000, 2),
                status_code=None,
                error_message="请求超时"
            )
        except httpx.ConnectError as e:
            return CheckResult(
                status=MonitorStatus.DOWN.value,
                response_time=round((time.time() - start_time) * 1000, 2),
                status_code=None,
                error_message=f"连接失败: {str(e)}"
            )
        except Exception as e:
            return CheckResult(
                status=MonitorStatus.DOWN.value,
                response_time=round((time.time() - start_time) * 1000, 2),
                status_code=None,
                error_message=f"检测异常: {str(e)}"
            )
            
    async def _check_alerts(self, db: Session, monitor: Monitor, result: CheckResult):
        """检查是否需要发送告警"""
        # 获取最近的检测记录
        recent_checks = db.query(Check).filter(
            Check.monitor_id == monitor.id
        ).order_by(Check.checked_at.desc()).limit(monitor.consecutive_failures).all()
        
        # 检查连续失败
        if result.status == MonitorStatus.DOWN.value:
            if len(recent_checks) >= monitor.consecutive_failures:
                # 检查是否都是失败状态
                all_down = all(c.status == MonitorStatus.DOWN.value for c in recent_checks[:monitor.consecutive_failures])
                
                # 检查是否已经发送过告警
                last_alert = db.query(Alert).filter(
                    Alert.monitor_id == monitor.id,
                    Alert.alert_type == AlertType.DOWN.value
                ).order_by(Alert.sent_at.desc()).first()
                
                # 如果连续失败且没有发送过告警，或者上次告警是恢复告警
                if all_down and (not last_alert or last_alert.alert_type == AlertType.RECOVERY.value):
                    await self._send_alert(db, monitor, AlertType.DOWN, 
                        f"🚨 网站监控告警\n\n"
                        f"名称: {monitor.name}\n"
                        f"URL: {monitor.url}\n"
                        f"状态: 无法访问\n"
                        f"错误: {result.error_message or '未知错误'}\n"
                        f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                    
        # 检查恢复
        elif result.status == MonitorStatus.UP.value:
            last_alert = db.query(Alert).filter(
                Alert.monitor_id == monitor.id,
                Alert.alert_type == AlertType.DOWN.value
            ).order_by(Alert.sent_at.desc()).first()
            
            # 如果之前有下线告警，发送恢复通知
            if last_alert and monitor.notify_on_recovery:
                await self._send_alert(db, monitor, AlertType.RECOVERY,
                    f"✅ 网站恢复通知\n\n"
                    f"名称: {monitor.name}\n"
                    f"URL: {monitor.url}\n"
                    f"状态: 已恢复正常\n"
                    f"响应时间: {result.response_time}ms\n"
                    f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                    
    async def _send_alert(self, db: Session, monitor: Monitor, alert_type: AlertType, message: str):
        """发送告警通知"""
        # 获取所有激活的通知渠道
        channels = db.query(NotificationChannel).filter(
            NotificationChannel.is_active == True
        ).all()
        
        for channel in channels:
            try:
                success = await self.notification_service.send(channel, message)
                
                # 记录告警
                alert = Alert(
                    monitor_id=monitor.id,
                    alert_type=alert_type.value,
                    message=message,
                    channel=channel.channel_type,
                    is_sent=success
                )
                db.add(alert)
                db.commit()
                
                if success:
                    logger.info(f"📢 告警已发送: {monitor.name} -> {channel.name}")
                else:
                    logger.warning(f"⚠️ 告警发送失败: {monitor.name} -> {channel.name}")
                    
            except Exception as e:
                logger.error(f"❌ 发送告警异常: {e}")
                
    def get_monitor_stats(self, monitor_id: int, hours: int = 24) -> Dict[str, Any]:
        """获取监控统计信息"""
        since = datetime.utcnow() - timedelta(hours=hours)
        
        checks = self.db.query(Check).filter(
            Check.monitor_id == monitor_id,
            Check.checked_at >= since
        ).all()
        
        if not checks:
            return {
                "total_checks": 0,
                "up_count": 0,
                "down_count": 0,
                "slow_count": 0,
                "uptime_percentage": 100.0,
                "avg_response_time": 0.0,
                "max_response_time": 0.0,
                "min_response_time": 0.0,
            }
            
        total = len(checks)
        up_count = sum(1 for c in checks if c.status == MonitorStatus.UP.value)
        down_count = sum(1 for c in checks if c.status == MonitorStatus.DOWN.value)
        slow_count = sum(1 for c in checks if c.status == MonitorStatus.SLOW.value)
        
        response_times = [c.response_time for c in checks if c.response_time is not None]
        
        return {
            "total_checks": total,
            "up_count": up_count,
            "down_count": down_count,
            "slow_count": slow_count,
            "uptime_percentage": round((up_count / total) * 100, 2) if total > 0 else 100.0,
            "avg_response_time": round(sum(response_times) / len(response_times), 2) if response_times else 0.0,
            "max_response_time": round(max(response_times), 2) if response_times else 0.0,
            "min_response_time": round(min(response_times), 2) if response_times else 0.0,
        }
