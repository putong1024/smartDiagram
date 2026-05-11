import { defineStore } from 'pinia'
import { ref } from 'vue'
import request from '@/api/request'
import type { LoginResult, UserInfo } from '@/types/api'

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem('token') || '')
  const user = ref<UserInfo | null>(JSON.parse(localStorage.getItem('user') || 'null'))

  function isLoggedIn() {
    return !!token.value
  }

  async function login(code: string) {
    const result = await request.post('/wx/login', { code }) as unknown as LoginResult
    token.value = result.token
    user.value = result.userInfo
    localStorage.setItem('token', result.token)
    localStorage.setItem('user', JSON.stringify(result.userInfo))
    return result
  }

  async function wxLogin() {
    return new Promise<void>((resolve, reject) => {
      // Web wx login — redirect to WeChat OAuth
      const redirectUri = encodeURIComponent(window.location.origin + '/auth/callback')
      const appId = import.meta.env.VITE_WX_APP_ID || ''
      if (!appId) {
        // Dev fallback: use mock login (only for development)
        console.warn('[Auth] VITE_WX_APP_ID not configured, using mock login for development')
        login('mock_dev_' + Date.now()).then(() => resolve()).catch(reject)
        return
      }
      window.location.href = `https://open.weixin.qq.com/connect/oauth2/authorize?appid=${appId}&redirect_uri=${redirectUri}&response_type=code&scope=snsapi_base#wechat_redirect`
    })
  }

  async function loginWithPassword(username: string, password: string) {
    const result = await request.post('/admin/auth/login', { username, password }) as unknown as LoginResult
    token.value = result.token
    user.value = result.userInfo
    localStorage.setItem('token', result.token)
    localStorage.setItem('user', JSON.stringify(result.userInfo))
    return result
  }

  function logout() {
    token.value = ''
    user.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('user')
  }

  return { token, user, isLoggedIn, login, wxLogin, loginWithPassword, logout }
})
