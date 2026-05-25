import axios from 'axios'
import type {
  Monitor,
  Check,
  Alert,
  NotificationChannel,
  DashboardData,
  CreateMonitorRequest,
  UpdateMonitorRequest,
  CreateChannelRequest,
  MonitorStats,
} from '../types'

const api = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json',
  },
})

// Monitor APIs
export const getMonitors = () => api.get<Monitor[]>('/monitors').then(res => res.data)

export const getMonitor = (id: number) => 
  api.get<Monitor>(`/monitors/${id}`).then(res => res.data)

export const createMonitor = (data: CreateMonitorRequest) =>
  api.post<Monitor>('/monitors', data).then(res => res.data)

export const updateMonitor = (id: number, data: UpdateMonitorRequest) =>
  api.put<Monitor>(`/monitors/${id}`, data).then(res => res.data)

export const deleteMonitor = (id: number) =>
  api.delete(`/monitors/${id}`).then(res => res.data)

export const getMonitorChecks = (id: number, hours: number = 24, limit: number = 100) =>
  api.get<Check[]>(`/monitors/${id}/checks`, { params: { hours, limit } }).then(res => res.data)

// Alert APIs
export const getAlerts = (params?: { monitor_id?: number; hours?: number; limit?: number }) =>
  api.get<Alert[]>('/alerts', { params }).then(res => res.data)

// Notification Channel APIs
export const getChannels = () =>
  api.get<NotificationChannel[]>('/channels').then(res => res.data)

export const createChannel = (data: CreateChannelRequest) =>
  api.post<NotificationChannel>('/channels', data).then(res => res.data)

export const updateChannel = (id: number, data: Partial<CreateChannelRequest>) =>
  api.put<NotificationChannel>(`/channels/${id}`, data).then(res => res.data)

export const deleteChannel = (id: number) =>
  api.delete(`/channels/${id}`).then(res => res.data)

export const testChannel = (id: number) =>
  api.post(`/channels/${id}/test`).then(res => res.data)

// Dashboard APIs
export const getDashboard = () =>
  api.get<DashboardData>('/dashboard').then(res => res.data)

// System APIs
export const getHealth = () =>
  api.get('/health').then(res => res.data)

export const getSystemInfo = () =>
  api.get('/info').then(res => res.data)

export default api
