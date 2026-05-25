import React, { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { 
  Activity, 
  Monitor, 
  AlertTriangle, 
  Clock,
  TrendingUp,
  TrendingDown,
  ArrowRight
} from 'lucide-react'
import { format } from 'date-fns'
import { zhCN } from 'date-fns/locale'
import { getDashboard } from '../utils/api'
import type { DashboardData, MonitorStatusOverview } from '../types'
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
} from 'recharts'

const COLORS = ['#10b981', '#ef4444', '#f59e0b']

const Dashboard: React.FC = () => {
  const [data, setData] = useState<DashboardData | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    const fetchData = async () => {
      try {
        const dashboardData = await getDashboard()
        setData(dashboardData)
      } catch (err) {
        setError('加载数据失败')
      } finally {
        setLoading(false)
      }
    }

    fetchData()
    const interval = setInterval(fetchData, 30000) // 每30秒刷新
    return () => clearInterval(interval)
  }, [])

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'up':
        return 'bg-green-100 text-green-800'
      case 'down':
        return 'bg-red-100 text-red-800'
      case 'slow':
        return 'bg-yellow-100 text-yellow-800'
      default:
        return 'bg-gray-100 text-gray-800'
    }
  }

  const getStatusText = (status: string) => {
    switch (status) {
      case 'up':
        return '正常'
      case 'down':
        return '故障'
      case 'slow':
        return '缓慢'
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

  if (error || !data) {
    return (
      <div className="text-center py-12">
        <p className="text-red-500">{error || '数据加载失败'}</p>
      </div>
    )
  }

  const { stats, monitors, recent_alerts, response_time_chart, status_distribution } = data

  const pieData = [
    { name: '正常', value: status_distribution.up },
    { name: '故障', value: status_distribution.down },
    { name: '缓慢', value: status_distribution.slow },
  ].filter(d => d.value > 0)

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">仪表盘</h1>
          <p className="mt-1 text-sm text-gray-500">实时监控您的网站状态</p>
        </div>
        <Link
          to="/monitors"
          className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md shadow-sm text-white bg-primary-600 hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500"
        >
          <Monitor className="mr-2 h-4 w-4" />
          管理监控
        </Link>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center">
            <div className="p-3 rounded-full bg-blue-100">
              <Monitor className="h-6 w-6 text-blue-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-500">监控任务</p>
              <p className="text-2xl font-semibold text-gray-900">{stats.total_monitors}</p>
            </div>
          </div>
          <div className="mt-4 flex items-center text-sm">
            <span className="text-green-600 font-medium">{stats.active_monitors}</span>
            <span className="ml-2 text-gray-500">个运行中</span>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center">
            <div className="p-3 rounded-full bg-green-100">
              <Activity className="h-6 w-6 text-green-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-500">可用率</p>
              <p className="text-2xl font-semibold text-gray-900">{stats.uptime_percentage.toFixed(2)}%</p>
            </div>
          </div>
          <div className="mt-4 flex items-center text-sm">
            {stats.uptime_percentage >= 99 ? (
              <>
                <TrendingUp className="h-4 w-4 text-green-500 mr-1" />
                <span className="text-green-600">表现良好</span>
              </>
            ) : (
              <>
                <TrendingDown className="h-4 w-4 text-red-500 mr-1" />
                <span className="text-red-600">需要关注</span>
              </>
            )}
          </div>
        </div>

        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center">
            <div className="p-3 rounded-full bg-yellow-100">
              <Clock className="h-6 w-6 text-yellow-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-500">平均响应</p>
              <p className="text-2xl font-semibold text-gray-900">{stats.avg_response_time.toFixed(0)}ms</p>
            </div>
          </div>
          <div className="mt-4 flex items-center text-sm">
            <span className="text-gray-500">24小时内</span>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center">
            <div className="p-3 rounded-full bg-red-100">
              <AlertTriangle className="h-6 w-6 text-red-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-500">告警</p>
              <p className="text-2xl font-semibold text-gray-900">{stats.alerts_24h}</p>
            </div>
          </div>
          <div className="mt-4 flex items-center text-sm">
            <span className="text-gray-500">24小时内</span>
          </div>
        </div>
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Response Time Chart */}
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-medium text-gray-900 mb-4">响应时间趋势 (24小时)</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={response_time_chart}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="hour" />
                <YAxis />
                <Tooltip />
                <Line 
                  type="monotone" 
                  dataKey="avg_response_time" 
                  stroke="#3b82f6" 
                  strokeWidth={2}
                  dot={false}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Status Distribution */}
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-medium text-gray-900 mb-4">状态分布 (24小时)</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={pieData}
                  cx="50%"
                  cy="50%"
                  innerRadius={60}
                  outerRadius={80}
                  paddingAngle={5}
                  dataKey="value"
                  label={({ name, value }) => `${name}: ${value}`}
                >
                  {pieData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Monitor Status */}
      <div className="bg-white rounded-lg shadow">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-medium text-gray-900">监控状态</h3>
        </div>
        <div className="divide-y divide-gray-200">
          {monitors.length === 0 ? (
            <div className="px-6 py-8 text-center text-gray-500">
              暂无监控任务，点击上方按钮添加
            </div>
          ) : (
            monitors.slice(0, 5).map((monitor) => (
              <div key={monitor.id} className="px-6 py-4 flex items-center justify-between hover:bg-gray-50">
                <div className="flex items-center space-x-4">
                  <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getStatusColor(monitor.status)}`}>
                    {getStatusText(monitor.status)}
                  </span>
                  <div>
                    <p className="text-sm font-medium text-gray-900">{monitor.name}</p>
                    <p className="text-xs text-gray-500">{monitor.url}</p>
                  </div>
                </div>
                <div className="flex items-center space-x-6 text-sm text-gray-500">
                  <div>
                    <span className="text-gray-400">响应时间:</span>{' '}
                    <span className={monitor.response_time && monitor.response_time > 3000 ? 'text-yellow-600' : 'text-gray-900'}>
                      {monitor.response_time ? `${monitor.response_time}ms` : '-'}
                    </span>
                  </div>
                  <div>
                    <span className="text-gray-400">可用率:</span>{' '}
                    <span className="text-gray-900">{monitor.uptime_24h.toFixed(2)}%</span>
                  </div>
                  <Link
                    to={`/monitors/${monitor.id}`}
                    className="text-primary-600 hover:text-primary-900"
                  >
                    <ArrowRight className="h-5 w-5" />
                  </Link>
                </div>
              </div>
            ))
          )}
        </div>
        {monitors.length > 5 && (
          <div className="px-6 py-3 border-t border-gray-200">
            <Link
              to="/monitors"
              className="text-sm text-primary-600 hover:text-primary-900 font-medium"
            >
              查看全部 {monitors.length} 个监控 →
            </Link>
          </div>
        )}
      </div>

      {/* Recent Alerts */}
      <div className="bg-white rounded-lg shadow">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-medium text-gray-900">最近告警</h3>
        </div>
        <div className="divide-y divide-gray-200">
          {recent_alerts.length === 0 ? (
            <div className="px-6 py-8 text-center text-gray-500">
              暂无告警记录
            </div>
          ) : (
            recent_alerts.slice(0, 5).map((alert) => (
              <div key={alert.id} className="px-6 py-4 hover:bg-gray-50">
                <div className="flex items-start space-x-3">
                  <AlertTriangle className={`h-5 w-5 mt-0.5 ${
                    alert.alert_type === 'down' ? 'text-red-500' :
                    alert.alert_type === 'recovery' ? 'text-green-500' :
                    'text-yellow-500'
                  }`} />
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-medium text-gray-900">
                      {alert.alert_type === 'down' ? '网站故障' :
                       alert.alert_type === 'recovery' ? '网站恢复' :
                       '响应缓慢'}
                    </p>
                    <p className="text-sm text-gray-500 mt-1">{alert.message}</p>
                    <p className="text-xs text-gray-400 mt-1">
                      {format(new Date(alert.sent_at), 'yyyy-MM-dd HH:mm:ss', { locale: zhCN })}
                    </p>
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

export default Dashboard
