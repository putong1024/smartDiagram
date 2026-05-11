<template>
  <div class="dashboard">
    <el-row :gutter="16">
      <el-col v-for="card in statCards" :key="card.label" :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-value">{{ card.value }}</div>
            <div class="stat-label">{{ card.label }}</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16" class="charts-row">
      <el-col :span="14">
        <el-card>
          <template #header>Chart Trend</template>
          <div v-if="trendData.length" class="chart-list">
            <div v-for="point in trendData" :key="point.date" class="chart-row">
              <span>{{ point.date }}</span>
              <span>{{ point.count }}</span>
            </div>
          </div>
          <div v-else class="chart-placeholder">Trend data is empty</div>
        </el-card>
      </el-col>
      <el-col :span="10">
        <el-card>
          <template #header>Chart Types</template>
          <div v-if="distributionData.length" class="dist-list">
            <div v-for="item in distributionData" :key="item.type" class="dist-item">
              <el-tag>{{ item.type }}</el-tag>
              <span>{{ item.count }}</span>
            </div>
          </div>
          <div v-else class="chart-placeholder">Distribution data is empty</div>
        </el-card>
      </el-col>
    </el-row>

    <el-card class="active-users">
      <template #header>Active Users</template>
      <el-table :data="activeUsers" stripe>
        <el-table-column prop="nickname" label="Nickname" />
        <el-table-column prop="chartCount" label="Charts" width="120" />
        <el-table-column prop="lastActive" label="Last Active" width="180" />
      </el-table>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { adminApi, type ActiveUserItem, type DashboardDistributionItem, type DashboardTrendItem } from '@/api/modules/admin'

interface StatCard {
  label: string
  value: string
}

const statCards = ref<StatCard[]>([
  { label: 'Total Users', value: '--' },
  { label: 'New Today', value: '--' },
  { label: 'Charts Today', value: '--' },
  { label: 'Total Charts', value: '--' },
])

const activeUsers = ref<ActiveUserItem[]>([])
const trendData = ref<DashboardTrendItem[]>([])
const distributionData = ref<DashboardDistributionItem[]>([])

onMounted(async () => {
  try {
    const [dashboardResult, activeUsersResult, trendResult, distributionResult] = await Promise.all([
      adminApi.getDashboard(),
      adminApi.getActiveUsers(),
      adminApi.getDashboardTrend(),
      adminApi.getDashboardDistribution(),
    ])

    statCards.value = [
      { label: 'Total Users', value: String(dashboardResult.data.totalUsers ?? '--') },
      { label: 'New Today', value: String(dashboardResult.data.newUsersToday ?? '--') },
      { label: 'Charts Today', value: String(dashboardResult.data.chartsToday ?? '--') },
      { label: 'Total Charts', value: String(dashboardResult.data.totalCharts ?? '--') },
    ]

    activeUsers.value = activeUsersResult.data || []
    trendData.value = trendResult.data || []
    distributionData.value = distributionResult.data || []
  } catch (error) {
    ElMessage.warning('Dashboard data is not ready yet')
  }
})
</script>

<style scoped>
.stat-card {
  padding: 8px 0;
  text-align: center;
}

.stat-value {
  color: #409eff;
  font-size: 32px;
  font-weight: 700;
}

.stat-label {
  margin-top: 4px;
  color: #666666;
  font-size: 14px;
}

.charts-row {
  margin-top: 16px;
}

.chart-placeholder {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 300px;
  color: #999999;
  background: #fafafa;
  border-radius: 4px;
}

.chart-list {
  max-height: 300px;
  overflow: auto;
}

.chart-row {
  display: flex;
  justify-content: space-between;
  padding: 10px 0;
  border-bottom: 1px solid #f1f5f9;
  color: #334155;
  font-size: 14px;
}

.dist-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
  min-height: 300px;
}

.dist-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 14px;
  background: #f8fafc;
  border-radius: 8px;
  color: #334155;
}

.active-users {
  margin-top: 16px;
}
</style>
