<template>
  <div class="preview-page" v-loading="loading">
    <div v-if="chart" class="preview-content">
      <div class="preview-header">
        <el-button text @click="$router.back()">← 返回</el-button>
        <h2>{{ chart.title }}</h2>
        <el-tag :type="typeTag(chart.chartType)" size="small">{{ typeLabel(chart.chartType) }}</el-tag>
      </div>

      <div class="preview-body">
        <div class="svg-container" v-if="chart.svgUrl">
          <img :src="chart.svgUrl" alt="chart preview" class="chart-image" />
        </div>
        <el-empty v-else description="暂无预览" />
      </div>

      <div class="export-bar">
        <el-button type="primary" :loading="exporting" @click="handleExport('svg')">导出 SVG</el-button>
        <el-button type="success" :loading="exporting" @click="handleExport('png')">导出 PNG</el-button>
        <el-button type="warning" :loading="exporting" @click="handleExport('vsdx')">导出 VSDX</el-button>
      </div>
    </div>
    <el-empty v-else-if="!loading" description="图表不存在" />
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { webApi } from '@/api/modules/web'
import type { ChartPreview as ChartPreviewType } from '@/types/api'

const route = useRoute()
const chart = ref<ChartPreviewType | null>(null)
const loading = ref(true)
const exporting = ref(false)

onMounted(async () => {
  const id = Number(route.params.id)
  if (!id) {
    loading.value = false
    return
  }
  try {
    chart.value = await webApi.getChartPreview(id)
  } catch {
    ElMessage.error('加载预览失败')
  } finally {
    loading.value = false
  }
})

async function handleExport(format: string) {
  if (!chart.value) return
  exporting.value = true
  try {
    const result = await webApi.exportChart(chart.value.id, format)
    if (!result.downloadUrl) {
      ElMessage.error('导出失败：无下载地址')
      return
    }
    // data URL → trigger download; CDN URL → open in new tab
    if (result.downloadUrl.startsWith('data:')) {
      const a = document.createElement('a')
      a.href = result.downloadUrl
      a.download = `${chart.value.title || 'chart'}.${format}`
      document.body.appendChild(a)
      a.click()
      document.body.removeChild(a)
      ElMessage.success(`已下载 .${format} 文件`)
    } else {
      window.open(result.downloadUrl, '_blank')
    }
  } catch {
    ElMessage.error('导出失败')
  } finally {
    exporting.value = false
  }
}

function typeTag(type: string) {
  return { er: 'primary', flow: 'success', class: 'warning' }[type] || 'info'
}

function typeLabel(type: string) {
  return { er: 'ER', flow: 'Flow', class: 'Class' }[type] || type
}
</script>

<style scoped>
.preview-page {
  max-width: 900px;
  margin: 0 auto;
  min-height: 400px;
}

.preview-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 24px;
}

.preview-header h2 {
  font-size: 20px;
  font-weight: 700;
  flex: 1;
}

.preview-body {
  background: #fff;
  border-radius: 8px;
  padding: 24px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.06);
  margin-bottom: 16px;
  min-height: 300px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.svg-container {
  width: 100%;
  overflow: auto;
}

.chart-image {
  width: 100%;
  height: auto;
}

.export-bar {
  display: flex;
  gap: 12px;
  justify-content: center;
}
</style>
