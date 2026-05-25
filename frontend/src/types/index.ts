export interface Monitor {
  id: number
  name: string
  url: string
  method: string
  interval: number
  timeout: number
  expected_status: number
  headers: Record<string, string>
  body?: string
  is_active: boolean
  created_at: string
  updated_at: string
  notify_on_down: boolean
  notify_on_recovery: boolean
  consecutive_failures: number
  // 统计字段
  last_check?: string
  last_status?: string
  avg_response_time: number
  uptime_percentage: number
  total_checks: number
  failure_count: number
}

export interface Check {
  id: number
  monitor_id: number
  status: 'up' | 'down' | 'slow'
  response_time?: number
  status_code?: number
  error_message?: string
  checked_at: string
  response_headers?: Record<string, string>
  response_body_snippet?: string
  dns_time?: number
  connect_time?: number
  ssl_time?: number
}

export interface Alert {
  id: number
  monitor_id: number
  alert_type: 'down' | 'recovery' | 'slow'
  message: string
  sent_at: string
  channel?: string
  is_sent: boolean
  error_info?: string
}

export interface NotificationChannel {
  id: number
  name: string
  channel_type: 'webhook' | 'email' | 'dingtalk' | 'wechat'
  config: Record<string, any>
  is_active: boolean
  created_at: string
}

export interface DashboardStats {
  total_monitors: number
  active_monitors: number
  up_monitors: number
  down_monitors: number
  slow_monitors: number
  uptime_percentage: number
  avg_response_time: number
  total_checks_24h: number
  alerts_24h: number
}

export interface MonitorStatusOverview {
  id: number
  name: string
  url: string
  status: string
  last_check?: string
  response_time?: number
  uptime_24h: number
}

export interface ChartDataPoint {
  hour: string
  avg_response_time: number
}

export interface DashboardData {
  stats: DashboardStats
  monitors: MonitorStatusOverview[]
  recent_alerts: Alert[]
  response_time_chart: ChartDataPoint[]
  status_distribution: {
    up: number
    down: number
    slow: number
  }
}

export interface CreateMonitorRequest {
  name: string
  url: string
  method?: string
  interval?: number
  timeout?: number
  expected_status?: number
  headers?: Record<string, string>
  body?: string
  is_active?: boolean
  notify_on_down?: boolean
  notify_on_recovery?: boolean
  consecutive_failures?: number
}

export interface UpdateMonitorRequest {
  name?: string
  url?: string
  method?: string
  interval?: number
  timeout?: number
  expected_status?: number
  headers?: Record<string, string>
  body?: string
  is_active?: boolean
  notify_on_down?: boolean
  notify_on_recovery?: boolean
  consecutive_failures?: number
}

export interface CreateChannelRequest {
  name: string
  channel_type: 'webhook' | 'email' | 'dingtalk' | 'wechat'
  config: Record<string, any>
  is_active?: boolean
}

export interface MonitorStats {
  total_checks: number
  up_count: number
  down_count: number
  slow_count: number
  uptime_percentage: number
  avg_response_time: number
  max_response_time: number
  min_response_time: number
}
