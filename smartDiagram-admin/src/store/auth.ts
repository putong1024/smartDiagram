import { defineStore } from 'pinia'
import { ref } from 'vue'
import { ADMIN_TOKEN_KEY } from '@/constants/auth'

export interface AdminUserInfo {
  username: string
  nickname: string
  role: string
}

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem(ADMIN_TOKEN_KEY) || '')
  const userInfo = ref<AdminUserInfo | null>(null)

  function setToken(value: string) {
    token.value = value
    localStorage.setItem(ADMIN_TOKEN_KEY, value)
  }

  function setUserInfo(value: AdminUserInfo | null) {
    userInfo.value = value
  }

  function logout() {
    token.value = ''
    userInfo.value = null
    localStorage.removeItem(ADMIN_TOKEN_KEY)
  }

  return {
    token,
    userInfo,
    setToken,
    setUserInfo,
    logout,
  }
})
