<template>
  <div class="template-page">
    <div class="page-header">
      <h2>模板库</h2>
      <p>从预设模板快速开始生成图表</p>
    </div>

    <div class="toolbar">
      <el-select v-model="filterType" placeholder="图表类型" clearable style="width: 140px" @change="loadTemplates">
        <el-option label="ER 图" value="er" />
        <el-option label="流程图" value="flow" />
        <el-option label="类图" value="class" />
      </el-select>
      <el-input v-model="keyword" placeholder="搜索模板名称" clearable style="width: 200px" @keyup.enter="loadTemplates" />
      <el-button type="primary" @click="loadTemplates">搜索</el-button>
    </div>

    <el-row v-loading="loading" :gutter="16">
      <el-col v-for="item in templates" :key="item.id" :span="8" class="template-col">
        <el-card shadow="hover" class="template-card" @click="goGenerate(item)">
          <div class="template-top">
            <el-tag :type="typeTag(item.chartType)" size="small">
              {{ typeLabel(item.chartType) }}
            </el-tag>
            <span class="template-use">{{ item.useCount }} 次使用</span>
          </div>
          <h3 class="template-name">{{ item.name }}</h3>
          <p class="template-desc">{{ item.description || '暂无描述' }}</p>
        </el-card>
      </el-col>
    </el-row>

    <el-empty v-if="!loading && templates.length === 0" description="暂无模板" />
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { webApi } from '@/api/modules/web'
import type { TemplateItem } from '@/types/api'

const router = useRouter()
const templates = ref<TemplateItem[]>([])
const loading = ref(false)
const filterType = ref('')
const keyword = ref('')

onMounted(() => {
  loadTemplates()
})

async function loadTemplates() {
  loading.value = true
  try {
    templates.value = await webApi.getTemplates({
      type: filterType.value || undefined,
      keyword: keyword.value || undefined,
    })
  } catch {
    templates.value = []
  } finally {
    loading.value = false
  }
}

function goGenerate(item: TemplateItem) {
  router.push(`/generate/${item.chartType}?templateId=${item.id}`)
}

function typeTag(type: string) {
  return { er: 'primary', flow: 'success', class: 'warning' }[type] || 'info'
}

function typeLabel(type: string) {
  return { er: 'ER', flow: 'Flow', class: 'Class' }[type] || type
}
</script>

<style scoped>
.template-page {
  max-width: 1100px;
  margin: 0 auto;
}

.page-header {
  margin-bottom: 24px;
}

.page-header h2 {
  font-size: 22px;
  font-weight: 700;
}

.page-header p {
  margin-top: 4px;
  font-size: 14px;
  color: #909399;
}

.toolbar {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
}

.template-col {
  margin-bottom: 16px;
}

.template-card {
  cursor: pointer;
  transition: transform 0.2s;
}
.template-card:hover {
  transform: translateY(-2px);
}

.template-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.template-use {
  font-size: 12px;
  color: #c0c4cc;
}

.template-name {
  font-size: 16px;
  font-weight: 600;
  margin-bottom: 8px;
}

.template-desc {
  font-size: 13px;
  color: #909399;
  line-height: 1.5;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
</style>
