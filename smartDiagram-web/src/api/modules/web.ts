import request, { type ApiResponse } from '@/api/request'
import type { LoginResult, TemplateItem, ChartItem, ChartPreview, GenerateResult, ExportResult, PageResult } from '@/types/api'

async function unwrap<T>(promise: Promise<{ data: ApiResponse<T> }>): Promise<T> {
  const response = await promise
  return response.data.data as T
}

export const webApi = {
  wxLogin(code: string) {
    return unwrap<LoginResult>(request.post('/wx/login', { code }))
  },

  getTemplates(params?: { type?: string; keyword?: string }) {
    return unwrap<TemplateItem[]>(request.get('/template/list', { params }))
  },

  getTemplateDetail(id: number) {
    return unwrap<TemplateItem>(request.get(`/template/${id}`))
  },

  generateChart(type: string, input: string, templateId?: number) {
    return unwrap<GenerateResult>(request.post(`/chart/generate/${type}`, { input, templateId }))
  },

  getMyCharts(params?: { type?: string; page?: number; size?: number }) {
    return unwrap<PageResult<ChartItem>>(request.get('/chart/my', { params }))
  },

  getChartPreview(id: number) {
    return unwrap<ChartPreview>(request.get(`/chart/${id}/preview`))
  },

  exportChart(id: number, format: string) {
    return unwrap<ExportResult>(request.get(`/chart/${id}/export/${format}`))
  },

  deleteChart(id: number) {
    return unwrap<void>(request.delete(`/chart/${id}`))
  },
}
