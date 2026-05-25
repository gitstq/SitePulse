import React, { useEffect, useState } from 'react'
import { format } from 'date-fns'
import { zhCN } from 'date-fns/locale'
import { AlertTriangle, CheckCircle, Clock } from 'lucide-react'
import { getAlerts } from '../utils/api'
import type { Alert } from '../types'

const Alerts: React.FC = () => {
  const [alerts, setAlerts] = useState<Alert[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchAlerts()
    const interval = setInterval(fetchAlerts, 30000)
    return () => clearInterval(interval)
  }, [])

  const fetchAlerts = async () => {
    try {
      const data = await getAlerts({ hours: 168, limit: 100 }) // 7天
      setAlerts(data)
    } catch (err) {
      console.error('加载告警失败', err)
    } finally {
      setLoading(false)
    }
  }

  const getAlertIcon = (type: string) => {
    switch (type) {
      case 'down':
        return <AlertTriangle className="h-5 w-5 text-red-500" />
      case 'recovery':
        return <CheckCircle className="h-5 w-5 text-green-500" />
      case 'slow':
        return <Clock className="h-5 w-5 text-yellow-500" />
      default:
        return <AlertTriangle className="h-5 w-5 text-gray-500" />
    }
  }

  const getAlertTypeText = (type: string) => {
    switch (type) {
      case 'down':
        return '网站故障'
      case 'recovery':
        return '网站恢复'
      case 'slow':
        return '响应缓慢'
      default:
        return '未知'
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">告警记录</h1>
        <p className="mt-1 text-sm text-gray-500">查看历史告警通知</p>
      </div>

      <div className="bg-white shadow rounded-lg overflow-hidden">
        <div className="divide-y divide-gray-200">
          {alerts.length === 0 ? (
            <div className="px-6 py-12 text-center text-gray-500">
              暂无告警记录
            </div>
          ) : (
            alerts.map((alert) => (
              <div key={alert.id} className="px-6 py-4 hover:bg-gray-50">
                <div className="flex items-start space-x-4">
                  <div className="flex-shrink-0 mt-1">
                    {getAlertIcon(alert.alert_type)}
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center justify-between">
                      <p className="text-sm font-medium text-gray-900">
                        {getAlertTypeText(alert.alert_type)}
                      </p>
                      <span className="text-xs text-gray-500">
                        {format(new Date(alert.sent_at), 'yyyy-MM-dd HH:mm:ss', { locale: zhCN })}
                      </span>
                    </div>
                    <p className="mt-1 text-sm text-gray-600 whitespace-pre-line">
                      {alert.message}
                    </p>
                    <div className="mt-2 flex items-center space-x-4 text-xs text-gray-500">
                      <span>渠道: {alert.channel || '未指定'}</span>
                      <span>状态: {alert.is_sent ? '已发送' : '发送失败'}</span>
                    </div>
                  </div>
                </div>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  )
}

export default Alerts
