"""
SitePulse - Notification Service
通知服务实现 - 支持多种通知渠道
"""

import json
import logging
from typing import Dict, Any

import httpx
from sqlalchemy.orm import Session

from models import NotificationChannel

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class NotificationService:
    """通知服务类"""
    
    def __init__(self, db_session: Session):
        self.db = db_session
        
    async def send(self, channel: NotificationChannel, message: str) -> bool:
        """发送通知到指定渠道"""
        try:
            if channel.channel_type == "webhook":
                return await self._send_webhook(channel.config, message)
            elif channel.channel_type == "dingtalk":
                return await self._send_dingtalk(channel.config, message)
            elif channel.channel_type == "wechat":
                return await self._send_wechat(channel.config, message)
            elif channel.channel_type == "email":
                return await self._send_email(channel.config, message)
            else:
                logger.warning(f"未知的通知渠道类型: {channel.channel_type}")
                return False
        except Exception as e:
            logger.error(f"发送通知失败: {e}")
            return False
            
    async def _send_webhook(self, config: Dict[str, Any], message: str) -> bool:
        """发送Webhook通知"""
        webhook_url = config.get("url")
        if not webhook_url:
            logger.error("Webhook URL未配置")
            return False
            
        headers = config.get("headers", {})
        headers["Content-Type"] = "application/json"
        
        payload = config.get("payload_template", {})
        # 替换模板变量
        if isinstance(payload, dict):
            payload_str = json.dumps(payload)
            payload_str = payload_str.replace("{{message}}", message)
            payload = json.loads(payload_str)
        else:
            payload = {"text": message}
            
        try:
            async with httpx.AsyncClient(timeout=30) as client:
                response = await client.post(webhook_url, json=payload, headers=headers)
                if response.status_code < 400:
                    logger.info("✅ Webhook发送成功")
                    return True
                else:
                    logger.error(f"Webhook发送失败: {response.status_code} - {response.text}")
                    return False
        except Exception as e:
            logger.error(f"Webhook请求异常: {e}")
            return False
            
    async def _send_dingtalk(self, config: Dict[str, Any], message: str) -> bool:
        """发送钉钉通知"""
        webhook_url = config.get("webhook_url")
        secret = config.get("secret")
        
        if not webhook_url:
            logger.error("钉钉Webhook URL未配置")
            return False
            
        # 如果有密钥，计算签名
        if secret:
            import time
            import hmac
            import hashlib
            import base64
            import urllib.parse
            
            timestamp = str(round(time.time() * 1000))
            string_to_sign = f"{timestamp}\n{secret}"
            hmac_code = hmac.new(
                secret.encode('utf-8'),
                string_to_sign.encode('utf-8'),
                digestmod=hashlib.sha256
            ).digest()
            sign = urllib.parse.quote_plus(base64.b64encode(hmac_code))
            webhook_url = f"{webhook_url}&timestamp={timestamp}&sign={sign}"
            
        payload = {
            "msgtype": "text",
            "text": {
                "content": message
            }
        }
        
        # 支持Markdown格式
        if config.get("use_markdown", False):
            payload = {
                "msgtype": "markdown",
                "markdown": {
                    "title": "SitePulse监控告警",
                    "text": message
                }
            }
            
        try:
            async with httpx.AsyncClient(timeout=30) as client:
                response = await client.post(webhook_url, json=payload)
                result = response.json()
                if result.get("errcode") == 0:
                    logger.info("✅ 钉钉通知发送成功")
                    return True
                else:
                    logger.error(f"钉钉通知发送失败: {result}")
                    return False
        except Exception as e:
            logger.error(f"钉钉通知请求异常: {e}")
            return False
            
    async def _send_wechat(self, config: Dict[str, Any], message: str) -> bool:
        """发送企业微信通知"""
        webhook_url = config.get("webhook_url")
        
        if not webhook_url:
            logger.error("企业微信Webhook URL未配置")
            return False
            
        payload = {
            "msgtype": "text",
            "text": {
                "content": message
            }
        }
        
        # 支持Markdown格式
        if config.get("use_markdown", False):
            payload = {
                "msgtype": "markdown",
                "markdown": {
                    "content": message
                }
            }
            
        try:
            async with httpx.AsyncClient(timeout=30) as client:
                response = await client.post(webhook_url, json=payload)
                result = response.json()
                if result.get("errcode") == 0:
                    logger.info("✅ 企业微信通知发送成功")
                    return True
                else:
                    logger.error(f"企业微信通知发送失败: {result}")
                    return False
        except Exception as e:
            logger.error(f"企业微信通知请求异常: {e}")
            return False
            
    async def _send_email(self, config: Dict[str, Any], message: str) -> bool:
        """发送邮件通知（简化版，实际项目中可使用aiohttp或aiosmtplib）"""
        # 邮件发送需要SMTP配置，这里仅作示例
        # 实际实现需要使用aiosmtplib库
        logger.info("📧 邮件通知功能需要配置SMTP服务器")
        logger.info(f"邮件内容: {message[:100]}...")
        return True
        
    def test_channel(self, channel: NotificationChannel) -> Dict[str, Any]:
        """测试通知渠道"""
        import asyncio
        
        test_message = (
            "🧪 SitePulse测试通知\n\n"
            "这是一条测试消息，用于验证通知渠道配置是否正确。\n"
            f"渠道类型: {channel.channel_type}\n"
            f"渠道名称: {channel.name}\n"
            f"如果您收到此消息，说明配置成功！"
        )
        
        try:
            loop = asyncio.get_event_loop()
            success = loop.run_until_complete(self.send(channel, test_message))
            
            return {
                "success": success,
                "message": "测试消息发送成功" if success else "测试消息发送失败",
                "channel": channel.name,
                "type": channel.channel_type
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"测试异常: {str(e)}",
                "channel": channel.name,
                "type": channel.channel_type
            }
