import axios, { type AxiosError, type AxiosResponse } from 'axios'

export interface ApiResponse<T = unknown> {
  code: number
  message?: string
  data: T
}

const request = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api',
  timeout: 15000,
})

request.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

request.interceptors.response.use(
  (response: AxiosResponse<ApiResponse<unknown>>) => {
    const result = response.data
    if (result.code !== 200) {
      if (result.code === 401) {
        localStorage.removeItem('token')
        localStorage.removeItem('user')
        window.location.assign('/login')
      }
      return Promise.reject(new Error(result.message || 'Request failed'))
    }
    return response
  },
  (error: AxiosError<{ message?: string }>) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      window.location.assign('/login')
    }
    const msg = error.response?.data?.message || error.message || 'Network error'
    return Promise.reject(new Error(msg))
  }
)

export default request
