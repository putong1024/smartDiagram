<template>
  <div class="callback-page">
    <p>{{ loading ? '正在登录...' : '登录完成，正在跳转...' }}</p>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/store/auth'
import { ElMessage } from 'element-plus'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()
const loading = ref(true)

onMounted(async () => {
  const code = route.query.code as string
  if (!code) {
    ElMessage.error('登录参数缺失')
    router.push('/login')
    return
  }
  try {
    await auth.login(code)
    router.push('/workspace')
  } catch {
    ElMessage.error('登录失败')
    router.push('/login')
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.callback-page {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100vh;
  color: #909399;
  font-size: 16px;
}
</style>
