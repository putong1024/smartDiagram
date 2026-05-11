<template>
  <div class="login-page">
    <div class="login-card">
      <div class="login-header">
        <h1 class="login-title">绘小智</h1>
        <p class="login-desc">智能图表生成工具</p>
      </div>
      <el-form @submit.prevent="handleLogin" class="login-form">
        <el-button type="primary" size="large" :loading="loading" class="wx-btn" @click="handleLogin">
          <el-icon><ChatLineSquare /></el-icon>
          微信扫码登录
        </el-button>
        <p class="login-tip">
          未注册用户将自动创建账号
        </p>
      </el-form>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/store/auth'
import { ChatLineSquare } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const router = useRouter()
const auth = useAuthStore()
const loading = ref(false)

async function handleLogin() {
  loading.value = true
  try {
    await auth.wxLogin()
    router.push('/workspace')
  } catch {
    ElMessage.error('登录失败，请重试')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-page {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100vh;
  background: linear-gradient(135deg, #409eff 0%, #1d7f86 100%);
}

.login-card {
  width: 400px;
  padding: 48px 40px;
  background: #fff;
  border-radius: 16px;
  box-shadow: 0 8px 32px rgba(0,0,0,0.12);
  text-align: center;
}

.login-header {
  margin-bottom: 32px;
}

.login-title {
  font-size: 32px;
  font-weight: 800;
  color: #303133;
}

.login-desc {
  margin-top: 8px;
  font-size: 14px;
  color: #909399;
}

.login-form {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.wx-btn {
  width: 100%;
  height: 48px;
  font-size: 16px;
  border-radius: 8px;
}

.login-tip {
  font-size: 12px;
  color: #c0c4cc;
}
</style>
