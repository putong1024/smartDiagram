<template>
  <div class="workspace">
    <div class="hero">
      <h2 class="hero-title">欢迎使用绘小智</h2>
      <p class="hero-desc">选择一种图表类型开始生成</p>
    </div>

    <div class="quick-actions">
      <el-row :gutter="16">
        <el-col v-for="item in entryCards" :key="item.type" :span="8">
          <el-card shadow="hover" class="entry-card" @click="goGenerate(item.type)">
            <div class="entry-icon" :style="{ background: item.color }">{{ item.label }}</div>
            <div class="entry-info">
              <h3>{{ item.title }}</h3>
              <p>{{ item.desc }}</p>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </div>

    <el-card class="recent-section">
      <template #header>
        <div class="section-header">
          <span>最近图表</span>
          <el-link type="primary" @click="$router.push('/charts')">查看全部</el-link>
        </div>
      </template>
      <el-table v-loading="loading" :data="recentCharts" stripe @row-click="goPreview">
        <el-table-column prop="title" label="名称" min-width="200" />
        <el-table-column prop="chartType" label="类型" width="120">
          <template #default="{ row }">
            <el-tag :type="typeTag(row.chartType)" size="small">{{ typeLabel(row.chartType) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="createdAt" label="创建时间" width="180" />
      </el-table>
      <el-empty v-if="!loading && recentCharts.length === 0" description="还没有图表，开始生成第一张吧" />
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { webApi } from '@/api/modules/web'
import type { ChartItem } from '@/types/api'

const router = useRouter()
const loading = ref(false)
const recentCharts = ref<ChartItem[]>([])

const entryCards = [
  { type: 'er', label: 'ER', title: 'SQL 转 ER 图', desc: '粘贴 CREATE TABLE 语句，自动生成实体关系图', color: 'linear-gradient(135deg, #409eff, #337ecc)' },
  { type: 'flow', label: 'FL', title: '文本转流程图', desc: '描述流程步骤即可生成流程图', color: 'linear-gradient(135deg, #67c23a, #529b2e)' },
  { type: 'class', label: 'CL', title: '代码转类图', desc: '粘贴 Java 源代码，自动生成 UML 类图', color: 'linear-gradient(135deg, #e6a23c, #cf9236)' },
]

onMounted(async () => {
  loading.value = true
  try {
    const result = await webApi.getMyCharts({ page: 1, size: 10 })
    recentCharts.value = result.records || []
  } catch {
    // silent
  } finally {
    loading.value = false
  }
})

function goGenerate(type: string) {
  router.push(`/generate/${type}`)
}

function goPreview(row: ChartItem) {
  router.push(`/charts/${row.id}`)
}

function typeTag(type: string) {
  return { er: 'primary', flow: 'success', class: 'warning' }[type] || 'info'
}

function typeLabel(type: string) {
  return { er: 'ER', flow: 'Flow', class: 'Class' }[type] || type
}
</script>

<style scoped>
.workspace {
  max-width: 1100px;
  margin: 0 auto;
}

.hero {
  text-align: center;
  padding: 40px 0 32px;
}

.hero-title {
  font-size: 28px;
  font-weight: 700;
  color: #303133;
}

.hero-desc {
  margin-top: 8px;
  font-size: 16px;
  color: #909399;
}

.quick-actions {
  margin-bottom: 24px;
}

.entry-card {
  cursor: pointer;
  transition: transform 0.2s;
}
.entry-card:hover {
  transform: translateY(-2px);
}

.entry-icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 48px;
  height: 48px;
  border-radius: 12px;
  font-size: 16px;
  font-weight: 700;
  color: #fff;
  margin-bottom: 12px;
}

.entry-info h3 {
  font-size: 16px;
  font-weight: 600;
  margin-bottom: 4px;
}

.entry-info p {
  font-size: 13px;
  color: #909399;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.recent-section {
  margin-top: 24px;
}
</style>
