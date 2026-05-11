import request from '@/api/request'
import type { ApiResponse, PageResult } from '@/types/api'

export interface LoginPayload {
  username: string
  password: string
}

export interface LoginResult {
  token: string
  userInfo?: {
    username: string
    nickname: string
    role: string
  }
}

export interface DashboardSummary {
  totalUsers: number
  newUsersToday: number
  chartsToday: number
  totalCharts: number
}

export interface DashboardTrendItem {
  date: string
  count: number
}

export interface DashboardDistributionItem {
  type: string
  count: number
}

export interface ActiveUserItem {
  id: number
  nickname: string
  lastActive: string
  chartCount: number
}

export const adminApi = {
  login(data: LoginPayload): Promise<ApiResponse<LoginResult>> {
    return request.post('/admin/auth/login', data) as unknown as Promise<ApiResponse<LoginResult>>
  },
  getDashboard(): Promise<ApiResponse<DashboardSummary>> {
    return request.get('/admin/dashboard') as unknown as Promise<ApiResponse<DashboardSummary>>
  },
  getDashboardTrend(): Promise<ApiResponse<DashboardTrendItem[]>> {
    return request.get('/admin/dashboard/trend') as unknown as Promise<ApiResponse<DashboardTrendItem[]>>
  },
  getDashboardDistribution(): Promise<ApiResponse<DashboardDistributionItem[]>> {
    return request.get('/admin/dashboard/distribution') as unknown as Promise<ApiResponse<DashboardDistributionItem[]>>
  },
  getActiveUsers(): Promise<ApiResponse<ActiveUserItem[]>> {
    return request.get('/admin/dashboard/active-users') as unknown as Promise<ApiResponse<ActiveUserItem[]>>
  },
  getTemplates(params: { type?: string; keyword?: string; page?: number; size?: number }): Promise<ApiResponse<PageResult<Record<string, unknown>>>> {
    return request.get('/admin/template', { params }) as unknown as Promise<
      ApiResponse<PageResult<Record<string, unknown>>>
    >
  },
  createTemplate(data: Record<string, unknown>): Promise<ApiResponse<unknown>> {
    return request.post('/admin/template', data) as unknown as Promise<ApiResponse<unknown>>
  },
  updateTemplate(id: number, data: Record<string, unknown>): Promise<ApiResponse<unknown>> {
    return request.put(`/admin/template/${id}`, data) as unknown as Promise<ApiResponse<unknown>>
  },
  deleteTemplate(id: number): Promise<ApiResponse<unknown>> {
    return request.delete(`/admin/template/${id}`) as unknown as Promise<ApiResponse<unknown>>
  },
  getUsers(params: { keyword?: string; page?: number; size?: number }): Promise<ApiResponse<PageResult<Record<string, unknown>>>> {
    return request.get('/admin/users', { params }) as unknown as Promise<
      ApiResponse<PageResult<Record<string, unknown>>>
    >
  },
  updateUserStatus(id: number, status: number): Promise<ApiResponse<unknown>> {
    return request.put(`/admin/users/${id}/status`, { status }) as unknown as Promise<ApiResponse<unknown>>
  },
  getAssets(params: { type?: string; page?: number; size?: number }): Promise<ApiResponse<PageResult<Record<string, unknown>>>> {
    return request.get('/admin/assets', { params }) as unknown as Promise<
      ApiResponse<PageResult<Record<string, unknown>>>
    >
  },
  toTemplate(id: number): Promise<ApiResponse<unknown>> {
    return request.post(`/admin/assets/${id}/to-template`) as unknown as Promise<ApiResponse<unknown>>
  },
  getSettings(): Promise<ApiResponse<Record<string, unknown>>> {
    return request.get('/admin/settings') as unknown as Promise<ApiResponse<Record<string, unknown>>>
  },
  updateSettings(data: Record<string, unknown>): Promise<ApiResponse<Record<string, unknown>>> {
    return request.put('/admin/settings', data) as unknown as Promise<ApiResponse<Record<string, unknown>>>
  },
}
