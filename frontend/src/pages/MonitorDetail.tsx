import React, { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { ArrowLeft, Save, Trash2 } from 'lucide-react'
import { getMonitor, updateMonitor, deleteMonitor, createMonitor } from '../utils/api'
import type { Monitor, CreateMonitorRequest } from '../types'

const MonitorDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const isNew = id === 'new'
  
  const [monitor, setMonitor] = useState<Partial<Monitor>>({
    name: '',
    url: '',
    method: 'GET',
    interval: 60,
    timeout: 30,
    expected_status: 200,
    headers: {},
    is_active: true,
    notify_on_down: true,
    notify_on_recovery: true,
    consecutive_failures: 1,
  })
  const [loading, setLoading] = useState(!isNew)
  const [saving, setSaving] = useState(false)

  useEffect(() => {
    if (!isNew && id) {
      fetchMonitor(parseInt(id))
    }
  }, [id])

  const fetchMonitor = async (monitorId: number) => {
    try {
      const data = await getMonitor(monitorId)
      setMonitor(data)
    } catch (err) {
      alert('加载监控任务失败')
      navigate('/monitors')
    } finally {
      setLoading(false)
    }
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setSaving(true)

    try {
      if (isNew) {
        await createMonitor(monitor as CreateMonitorRequest)
      } else if (id) {
        await updateMonitor(parseInt(id), monitor)
      }
      navigate('/monitors')
    } catch (err) {
      alert('保存失败')
    } finally {
      setSaving(false)
    }
  }

  const handleDelete = async () => {
    if (!confirm('确定要删除这个监控任务吗？')) return
    try {
      if (id) {
        await deleteMonitor(parseInt(id))
        navigate('/monitors')
      }
    } catch (err) {
      alert('删除失败')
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
        <div className="flex items-center space-x-4">
          <button
            onClick={() => navigate('/monitors')}
            className="p-2 text-gray-400 hover:text-gray-600"
          >
            <ArrowLeft className="h-6 w-6" />
          </button>
          <div>
            <h1 className="text-2xl font-bold text-gray-900">
              {isNew ? '添加监控' : '编辑监控'}
            </h1>
          </div>
        </div>
        {!isNew && (
          <button
            onClick={handleDelete}
            className="inline-flex items-center px-4 py-2 border border-red-300 text-sm font-medium rounded-md text-red-700 bg-white hover:bg-red-50"
          >
            <Trash2 className="mr-2 h-4 w-4" />
            删除
          </button>
        )}
      </div>

      <form onSubmit={handleSubmit} className="bg-white shadow rounded-lg p-6 space-y-6">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div>
            <label className="block text-sm font-medium text-gray-700">监控名称</label>
            <input
              type="text"
              required
              value={monitor.name}
              onChange={(e) => setMonitor({ ...monitor, name: e.target.value })}
              className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 sm:text-sm border px-3 py-2"
              placeholder="例如：公司官网"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700">监控URL</label>
            <input
              type="url"
              required
              value={monitor.url}
              onChange={(e) => setMonitor({ ...monitor, url: e.target.value })}
              className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 sm:text-sm border px-3 py-2"
              placeholder="https://example.com"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700">请求方法</label>
            <select
              value={monitor.method}
              onChange={(e) => setMonitor({ ...monitor, method: e.target.value })}
              className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 sm:text-sm border px-3 py-2"
            >
              <option value="GET">GET</option>
              <option value="POST">POST</option>
              <option value="PUT">PUT</option>
              <option value="DELETE">DELETE</option>
              <option value="HEAD">HEAD</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700">期望状态码</label>
            <input
              type="number"
              value={monitor.expected_status}
              onChange={(e) => setMonitor({ ...monitor, expected_status: parseInt(e.target.value) })}
              className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 sm:text-sm border px-3 py-2"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700">检测间隔（秒）</label>
            <input
              type="number"
              min="10"
              max="86400"
              value={monitor.interval}
              onChange={(e) => setMonitor({ ...monitor, interval: parseInt(e.target.value) })}
              className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 sm:text-sm border px-3 py-2"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700">超时时间（秒）</label>
            <input
              type="number"
              min="1"
              max="300"
              value={monitor.timeout}
              onChange={(e) => setMonitor({ ...monitor, timeout: parseInt(e.target.value) })}
              className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 sm:text-sm border px-3 py-2"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700">连续失败次数告警</label>
            <input
              type="number"
              min="1"
              max="10"
              value={monitor.consecutive_failures}
              onChange={(e) => setMonitor({ ...monitor, consecutive_failures: parseInt(e.target.value) })}
              className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 sm:text-sm border px-3 py-2"
            />
            <p className="mt-1 text-xs text-gray-500">连续失败多少次后发送告警</p>
          </div>
        </div>

        <div className="border-t pt-6">
          <h3 className="text-lg font-medium text-gray-900 mb-4">通知设置</h3>
          <div className="space-y-4">
            <label className="flex items-center">
              <input
                type="checkbox"
                checked={monitor.notify_on_down}
                onChange={(e) => setMonitor({ ...monitor, notify_on_down: e.target.checked })}
                className="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
              />
              <span className="ml-2 text-sm text-gray-700">网站下线时发送通知</span>
            </label>
            <label className="flex items-center">
              <input
                type="checkbox"
                checked={monitor.notify_on_recovery}
                onChange={(e) => setMonitor({ ...monitor, notify_on_recovery: e.target.checked })}
                className="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
              />
              <span className="ml-2 text-sm text-gray-700">网站恢复时发送通知</span>
            </label>
          </div>
        </div>

        <div className="flex justify-end space-x-4 pt-6 border-t">
          <button
            type="button"
            onClick={() => navigate('/monitors')}
            className="px-4 py-2 border border-gray-300 rounded-md text-sm font-medium text-gray-700 bg-white hover:bg-gray-50"
          >
            取消
          </button>
          <button
            type="submit"
            disabled={saving}
            className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md shadow-sm text-white bg-primary-600 hover:bg-primary-700 disabled:opacity-50"
          >
            <Save className="mr-2 h-4 w-4" />
            {saving ? '保存中...' : '保存'}
          </button>
        </div>
      </form>
    </div>
  )
}

export default MonitorDetail
