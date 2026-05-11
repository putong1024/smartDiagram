<template>
  <div class="chart-list-page">
    <div class="page-header">
      <h2>我的图表</h2>
      <el-button type="primary" @click="$router.push('/workspace')">新建图表</el-button>
    </div>

    <div class="toolbar">
      <el-select v-model="filterType" placeholder="图表类型" clearable style="width: 140px" @change="loadCharts(1)">
        <el-option label="ER 图" value="er" />
        <el-option label="流程图" value="flow" />
        <el-option label="类图" value="class" />
      </el-select>
    </div>

    <el-table v-loading="loading" :data="chartList" stripe @row-click="goPreview">
      <el-table-column label="预览" width="100">
        <template #default="{ row }">
          <el-image
            v-if="row.thumbnailUrl"
            :src="row.thumbnailUrl"
            style="width: 60px; height: 40px; border-radius: 4px;"
            fit="cover"
          />
          <div v-else class="thumb-placeholder">{{ typeLabel(row.chartType) }}</div>
        </template>
      </el-table-column>
      <el-table-column prop="title" label="名称" min-width="200" />
      <el-table-column prop="chartType" label="类型" width="100">
        <template #default="{ row }">
          <el-tag :type="typeTag(row.chartType)" size="small">{{ typeLabel(row.chartType) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="createdAt" label="创建时间" width="180" />
      <el-table-column label="操作" width="120">
        <template #default="{ row }">
          <el-button size="small" type="danger" text @click.stop="handleDelete(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <div class="pagination">
      <el-pagination
        v-model:current-page="page"
        :page-size="20"
        :total="total"
        layout="prev, pager, next"
        background
        @current-change="loadCharts"
      />
    </div>

    <el-empty v-if="!loading && chartList.length === 0" description="还没有图表" />
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { webApi } from '@/api/modules/web'
import type { ChartItem } from '@/types/api'

const router = useRouter()
const chartList = ref<ChartItem[]>([])
const loading = ref(false)
const filterType = ref('')
const page = ref(1)
const total = ref(0)

onMounted(() => {
  loadCharts(1)
})

async function loadCharts(p?: number) {
  if (p) page.value = p
  loading.value = true
  try {
    const result = await webApi.getMyCharts({ type: filterType.value || undefined, page: page.value, size: 20 })
    chartList.value = result.records || []
    total.value = result.total || 0
  } catch {
    chartList.value = []
  } finally {
    loading.value = false
  }
}

function goPreview(row: ChartItem) {
  router.push(`/charts/${row.id}`)
}

async function handleDelete(row: ChartItem) {
  await ElMessageBox.confirm('确定删除该图表？', '确认')
  await webApi.deleteChart(row.id)
  ElMessage.success('已删除')
  loadCharts()
}

function typeTag(type: string) {
  return { er: 'primary', flow: 'success', class: 'warning' }[type] || 'info'
}

function typeLabel(type: string) {
  return { er: 'ER', flow: 'Flow', class: 'Class' }[type] || type
}
</script>

<style scoped>
.chart-list-page {
  max-width: 1100px;
  margin: 0 auto;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.page-header h2 {
  font-size: 22px;
  font-weight: 700;
}

.toolbar {
  margin-bottom: 16px;
}

.thumb-placeholder {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 60px;
  height: 40px;
  background: #f5f7fa;
  border-radius: 4px;
  font-size: 11px;
  color: #c0c4cc;
}

.pagination {
  display: flex;
  justify-content: flex-end;
  margin-top: 16px;
}
</style>
