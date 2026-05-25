import React, { useEffect, useState } from 'react'
import { Plus, Trash2, Send } from 'lucide-react'
import { getChannels, createChannel, deleteChannel, testChannel } from '../utils/api'
import type { NotificationChannel, CreateChannelRequest } from '../types'

const Settings: React.FC = () => {
  const [channels, setChannels] = useState<NotificationChannel[]>([])
  const [loading, setLoading] = useState(true)
  const [showAddForm, setShowAddForm] = useState(false)
  const [newChannel, setNewChannel] = useState<CreateChannelRequest>({
    name: '',
    channel_type: 'webhook',
    config: {},
    is_active: true,
  })

  useEffect(() => {
    fetchChannels()
  }, [])

  const fetchChannels = async () => {
    try {
      const data = await getChannels()
      setChannels(data)
    } catch (err) {
      console.error('加载通知渠道失败', err)
    } finally {
      setLoading(false)
    }
  }

  const handleAddChannel = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      await createChannel(newChannel)
      setShowAddForm(false)
      setNewChannel({ name: '', channel_type: 'webhook', config: {}, is_active: true })
      fetchChannels()
    } catch (err) {
      alert('添加失败')
    }
  }

  const handleDeleteChannel = async (id: number) => {
    if (!confirm('确定要删除这个通知渠道吗？')) return
    try {
      await deleteChannel(id)
      fetchChannels()
    } catch (err) {
      alert('删除失败')
    }
  }

  const handleTestChannel = async (id: number) => {
    try {
      const result = await testChannel(id)
      alert(result.message)
    } catch (err) {
      alert('测试失败')
    }
  }

  const getChannelTypeText = (type: string) => {
    const map: Record<string, string> = {
      webhook: 'Webhook',
      email: '邮件',
      dingtalk: '钉钉',
      wechat: '企业微信',
    }
    return map[type] || type
  }

  const renderConfigFields = () => {
    switch (newChannel.channel_type) {
      case 'webhook':
        return (
          <div>
            <label className="block text-sm font-medium text-gray-700">Webhook URL</label>
            <input
              type="url"
              required
              value={newChannel.config.url || ''}
              onChange={(e) => setNewChannel({
                ...newChannel,
                config: { ...newChannel.config, url: e.target.value }
              })}
              className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 sm:text-sm border px-3 py-2"
              placeholder="https://hooks.example.com/webhook"
            />
          </div>
        )
      case 'dingtalk':
        return (
          <>
            <div>
              <label className="block text-sm font-medium text-gray-700">Webhook URL</label>
              <input
                type="url"
                required
                value={newChannel.config.webhook_url || ''}
                onChange={(e) => setNewChannel({
                  ...newChannel,
                  config: { ...newChannel.config, webhook_url: e.target.value }
                })}
                className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 sm:text-sm border px-3 py-2"
                placeholder="https://oapi.dingtalk.com/robot/send?access_token=xxx"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700">密钥（可选）</label>
              <input
                type="text"
                value={newChannel.config.secret || ''}
                onChange={(e) => setNewChannel({
                  ...newChannel,
                  config: { ...newChannel.config, secret: e.target.value }
                })}
                className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 sm:text-sm border px-3 py-2"
                placeholder="SECxxx"
              />
            </div>
          </>
        )
      case 'wechat':
        return (
          <div>
            <label className="block text-sm font-medium text-gray-700">Webhook URL</label>
            <input
              type="url"
              required
              value={newChannel.config.webhook_url || ''}
              onChange={(e) => setNewChannel({
                ...newChannel,
                config: { ...newChannel.config, webhook_url: e.target.value }
              })}
              className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 sm:text-sm border px-3 py-2"
              placeholder="https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=xxx"
            />
          </div>
        )
      default:
        return null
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
        <h1 className="text-2xl font-bold text-gray-900">设置</h1>
        <p className="mt-1 text-sm text-gray-500">配置通知渠道和其他设置</p>
      </div>

      {/* Notification Channels */}
      <div className="bg-white shadow rounded-lg">
        <div className="px-6 py-4 border-b border-gray-200 flex items-center justify-between">
          <h2 className="text-lg font-medium text-gray-900">通知渠道</h2>
          <button
            onClick={() => setShowAddForm(true)}
            className="inline-flex items-center px-3 py-1.5 border border-transparent text-sm font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700"
          >
            <Plus className="mr-1 h-4 w-4" />
            添加渠道
          </button>
        </div>

        {showAddForm && (
          <div className="px-6 py-4 bg-gray-50 border-b border-gray-200">
            <form onSubmit={handleAddChannel} className="space-y-4">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700">名称</label>
                  <input
                    type="text"
                    required
                    value={newChannel.name}
                    onChange={(e) => setNewChannel({ ...newChannel, name: e.target.value })}
                    className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 sm:text-sm border px-3 py-2"
                    placeholder="例如：钉钉告警"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700">类型</label>
                  <select
                    value={newChannel.channel_type}
                    onChange={(e) => setNewChannel({ 
                      ...newChannel, 
                      channel_type: e.target.value as any,
                      config: {}
                    })}
                    className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 sm:text-sm border px-3 py-2"
                  >
                    <option value="webhook">Webhook</option>
                    <option value="dingtalk">钉钉</option>
                    <option value="wechat">企业微信</option>
                  </select>
                </div>
              </div>

              {renderConfigFields()}

              <div className="flex justify-end space-x-3">
                <button
                  type="button"
                  onClick={() => setShowAddForm(false)}
                  className="px-4 py-2 border border-gray-300 rounded-md text-sm font-medium text-gray-700 bg-white hover:bg-gray-50"
                >
                  取消
                </button>
                <button
                  type="submit"
                  className="px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700"
                >
                  添加
                </button>
              </div>
            </form>
          </div>
        )}

        <div className="divide-y divide-gray-200">
          {channels.length === 0 ? (
            <div className="px-6 py-8 text-center text-gray-500">
              暂无通知渠道，点击上方按钮添加
            </div>
          ) : (
            channels.map((channel) => (
              <div key={channel.id} className="px-6 py-4 flex items-center justify-between hover:bg-gray-50">
                <div>
                  <p className="text-sm font-medium text-gray-900">{channel.name}</p>
                  <p className="text-xs text-gray-500">
                    {getChannelTypeText(channel.channel_type)} · {channel.is_active ? '已启用' : '已禁用'}
                  </p>
                </div>
                <div className="flex items-center space-x-2">
                  <button
                    onClick={() => handleTestChannel(channel.id)}
                    className="p-2 text-gray-400 hover:text-primary-600"
                    title="测试"
                  >
                    <Send className="h-4 w-4" />
                  </button>
                  <button
                    onClick={() => handleDeleteChannel(channel.id)}
                    className="p-2 text-gray-400 hover:text-red-600"
                    title="删除"
                  >
                    <Trash2 className="h-4 w-4" />
                  </button>
                </div>
              </div>
            ))
          )}
        </div>
      </div>

      {/* About */}
      <div className="bg-white shadow rounded-lg p-6">
        <h2 className="text-lg font-medium text-gray-900 mb-4">关于 SitePulse</h2>
        <div className="text-sm text-gray-600 space-y-2">
          <p>SitePulse 是一个开源的网站监控与可用性检测平台。</p>
          <p>版本: 1.0.0</p>
          <p>许可证: MIT</p>
        </div>
      </div>
    </div>
  )
}

export default Settings
