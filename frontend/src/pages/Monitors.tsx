import React, { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Plus, Edit2, Trash2, Play, Pause, ExternalLink } from 'lucide-react'
import { getMonitors, deleteMonitor, updateMonitor } from '../utils/api'
import type { Monitor } from '../types'

const Monitors: React.FC = () => {
  const [monitors, setMonitors] = useState<Monitor[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetchMonitors()
    const interval = setInterval(fetchMonitors, 30000)
    return () => clearInterval(interval)
  }, [])

  const fetchMonitors = async () => {
    try {
      const data = await getMonitors()
      setMonitors(data)
    } catch (err) {
      setError('加载监控任务失败')
    } finally {
      setLoading(false)
    }
  }

  const handleDelete = async (id: number) => {
    if (!confirm('确定要删除这个监控任务吗？')) return
    try {
      await deleteMonitor(id)
      setMonitors(monitors.filter(m => m.id !== id))
    } catch (err) {
      alert('删除失败')
    }
  }

  const handleToggle = async (monitor: Monitor) => {
    try {
      await updateMonitor(monitor.id, { is_active: !monitor.is_active })
      setMonitors(monitors.map(m => 
        m.id === monitor.id ? { ...m, is_active: !m.is_active } : m
      ))
    } catch (err) {
      alert('操作失败')
    }
  }

  const getStatusColor = (status?: string) => {
    switch (status) {
      case 'up': return 'bg-green-100 text-green-800'
      case 'down': return 'bg-red-100 text-red-800'
      case 'slow': return 'bg-yellow-100 text-yellow-800'
      default: return 'bg-gray-100 text-gray-800'
    }
  }

  const getStatusText = (status?: string) => {
    switch (status) {
      case 'up': return '正常'
      case 'down': return '故障'
      case 'slow': return '缓慢'
      default: return '未知'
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
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">监控任务</h1>
          <p className="mt-1 text-sm text-gray-500">管理您的网站监控</p>
        </div>
        <Link
          to="/monitors/new"
          className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md shadow-sm text-white bg-primary-600 hover:bg-primary-700"
        >
          <Plus className="mr-2 h-4 w-4" />
          添加监控
        </Link>
      </div>

      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded">
          {error}
        </div>
      )}

      <div className="bg-white shadow rounded-lg overflow-hidden">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-50">
            <tr>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">状态</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">名称</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">URL</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">响应时间</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">可用率</th>
              <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">操作</th>
            </tr>
          </thead>
          <tbody className="bg-white divide-y divide-gray-200">
            {monitors.length === 0 ? (
              <tr>
                <td colSpan={6} className="px-6 py-8 text-center text-gray-500">
                  暂无监控任务，点击右上角添加
                </td>
              </tr>
            ) : (
              monitors.map((monitor) => (
                <tr key={monitor.id} className="hover:bg-gray-50">
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getStatusColor(monitor.last_status)}`}>
                      {getStatusText(monitor.last_status)}
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="text-sm font-medium text-gray-900">{monitor.name}</div>
                    <div className="text-xs text-gray-500">
                      {monitor.is_active ? '运行中' : '已暂停'} · 每{monitor.interval}秒
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <a 
                      href={monitor.url} 
                      target="_blank" 
                      rel="noopener noreferrer"
                      className="text-sm text-primary-600 hover:text-primary-900 flex items-center"
                    >
                      {monitor.url}
                      <ExternalLink className="ml-1 h-3 w-3" />
                    </a>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    {monitor.avg_response_time ? `${monitor.avg_response_time.toFixed(0)}ms` : '-'}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    {monitor.uptime_percentage.toFixed(2)}%
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                    <div className="flex items-center justify-end space-x-2">
                      <button
                        onClick={() => handleToggle(monitor)}
                        className="text-gray-400 hover:text-gray-600"
                        title={monitor.is_active ? '暂停' : '启动'}
                      >
                        {monitor.is_active ? <Pause className="h-4 w-4" /> : <Play className="h-4 w-4" />}
                      </button>
                      <Link
                        to={`/monitors/${monitor.id}`}
                        className="text-primary-600 hover:text-primary-900"
                        title="详情"
                      >
                        <Edit2 className="h-4 w-4" />
                      </Link>
                      <button
                        onClick={() => handleDelete(monitor.id)}
                        className="text-red-600 hover:text-red-900"
                        title="删除"
                      >
                        <Trash2 className="h-4 w-4" />
                      </button>
                    </div>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  )
}

export default Monitors
