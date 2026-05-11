import axios, { type AxiosError } from 'axios'
import { ElMessage } from 'element-plus'
import { ADMIN_TOKEN_KEY } from '@/constants/auth'
import type { ApiResponse } from '@/types/api'

const request = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api',
  timeout: 15000,
})

request.interceptors.request.use((config) => {
  const token = localStorage.getItem(ADMIN_TOKEN_KEY)
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

request.interceptors.response.use(
  (response) => {
    const result = response.data as ApiResponse<unknown>
    if (result.code !== 200) {
      ElMessage.error(result.message || 'Request failed')
      return Promise.reject(new Error(result.message || 'Request failed'))
    }
    return result as any
  },
  (error: AxiosError<{ message?: string }>) => {
    if (error.response?.status === 401) {
      localStorage.removeItem(ADMIN_TOKEN_KEY)
      window.location.assign('/login')
    }
    ElMessage.error(error.response?.data?.message || error.message || 'Network error')
    return Promise.reject(error)
  }
)

export default request
