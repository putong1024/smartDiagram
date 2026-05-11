export interface ApiResponse<T = unknown> {
  code: number
  message?: string
  data: T
}

export interface PageResult<T> {
  records: T[]
  total: number
  page: number
  size: number
}

export interface UserInfo {
  id: number
  nickname: string
  avatarUrl?: string
  status: number
}

export interface LoginResult {
  token: string
  userInfo: UserInfo
}

export interface TemplateItem {
  id: number
  name: string
  chartType: string
  description?: string
  sourceData?: string
  thumbnailUrl?: string
  useCount: number
  status: number
  createdAt: string
}

export interface ChartItem {
  id: number
  title: string
  chartType: string
  sourceInput?: string
  svgUrl?: string
  thumbnailUrl?: string
  status: number
  createdAt: string
}

export interface ChartPreview {
  id: number
  title: string
  chartType: string
  svgUrl?: string
  pngUrl?: string
  vsdxUrl?: string
  thumbnailUrl?: string
}

export interface GenerateResult {
  id: number
  title: string
  chartType: string
  svgUrl: string
  thumbnailUrl: string
}

export interface ExportResult {
  id: number
  format: string
  downloadUrl: string
}
