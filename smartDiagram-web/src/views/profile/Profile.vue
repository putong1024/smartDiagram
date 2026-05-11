<template>
  <div class="profile-page">
    <div class="profile-header">
      <el-avatar :size="72" :src="auth.user?.avatarUrl" class="profile-avatar" />
      <div class="profile-info">
        <h2>{{ auth.user?.nickname || '未登录' }}</h2>
        <p>ID: {{ auth.user?.id }}</p>
      </div>
    </div>

    <el-row :gutter="16" class="stats-row">
      <el-col :span="8">
        <el-card shadow="hover">
          <div class="stat-item">
            <span class="stat-num">{{ stats.er }}</span>
            <span class="stat-label">ER 图</span>
          </div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover">
          <div class="stat-item">
            <span class="stat-num">{{ stats.flow }}</span>
            <span class="stat-label">流程图</span>
          </div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover">
          <div class="stat-item">
            <span class="stat-num">{{ stats.class }}</span>
            <span class="stat-label">类图</span>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-card class="profile-actions">
      <template #header>账号操作</template>
      <el-button type="danger" text @click="handleLogout">退出登录</el-button>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/store/auth'
import { webApi } from '@/api/modules/web'

const router = useRouter()
const auth = useAuthStore()
const stats = reactive({ er: 0, flow: 0, class: 0 })

onMounted(async () => {
  try {
    const result = await webApi.getMyCharts({ page: 1, size: 999 })
    const charts = result.records || []
    stats.er = charts.filter((c: any) => c.chartType === 'er').length
    stats.flow = charts.filter((c: any) => c.chartType === 'flow').length
    stats.class = charts.filter((c: any) => c.chartType === 'class').length
  } catch {
    // silent
  }
})

function handleLogout() {
  auth.logout()
  router.push('/login')
}
</script>

<style scoped>
.profile-page {
  max-width: 800px;
  margin: 0 auto;
}

.profile-header {
  display: flex;
  align-items: center;
  gap: 24px;
  padding: 32px;
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.06);
  margin-bottom: 24px;
}

.profile-info h2 {
  font-size: 22px;
  font-weight: 700;
}

.profile-info p {
  margin-top: 4px;
  font-size: 14px;
  color: #909399;
}

.stats-row {
  margin-bottom: 24px;
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 12px 0;
}

.stat-num {
  font-size: 28px;
  font-weight: 700;
  color: #409eff;
}

.stat-label {
  margin-top: 4px;
  font-size: 13px;
  color: #909399;
}

.profile-actions {
  margin-bottom: 24px;
}
</style>
