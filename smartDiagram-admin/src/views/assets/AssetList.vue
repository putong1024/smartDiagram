<template>
  <el-card>
    <div class="toolbar">
      <el-select v-model="filterType" placeholder="Chart type" clearable style="width: 160px">
        <el-option label="ER" value="er" />
        <el-option label="Flow" value="flow" />
        <el-option label="Class" value="class" />
      </el-select>
      <el-button @click="loadAssets">Search</el-button>
      <el-button type="primary" :disabled="!selectedId" @click="handleToTemplate">Convert to Template</el-button>
    </div>

    <el-row :gutter="12">
      <el-col v-for="item in assets" :key="item.id" :span="6" class="asset-col">
        <el-card :class="{ active: selectedId === item.id }" shadow="hover" @click="selectedId = item.id">
          <div class="asset-thumb">
            <img v-if="item.thumbnailUrl" :src="item.thumbnailUrl" alt="preview" class="asset-image" />
            <span v-else>Preview placeholder</span>
          </div>
          <div class="asset-info">
            <div class="asset-title">{{ item.title || `Chart #${item.id}` }}</div>
            <el-tag size="small">{{ typeLabel(item.chartType) }}</el-tag>
            <div class="asset-meta">{{ item.createdAt || '--' }}</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <div class="pagination">
      <el-pagination
        v-model:current-page="page"
        :page-size="20"
        :total="total"
        layout="prev, pager, next"
        background
        @current-change="loadAssets"
      />
    </div>
  </el-card>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { adminApi } from '@/api/modules/admin'

interface AssetItem {
  id: number
  title?: string
  chartType: string
  createdAt?: string
  thumbnailUrl?: string
}

const assets = ref<AssetItem[]>([])
const filterType = ref('')
const page = ref(1)
const total = ref(0)
const selectedId = ref<number | null>(null)

onMounted(() => {
  loadAssets()
})

function extractRecords(data: Record<string, unknown> | undefined) {
  if (!data) {
    return []
  }
  return (data.records as AssetItem[] | undefined) || (data.list as AssetItem[] | undefined) || []
}

async function loadAssets() {
  const result = await adminApi.getAssets({
    type: filterType.value,
    page: page.value,
    size: 20,
  })
  assets.value = extractRecords(result.data as any)
  total.value = Number((result.data as any)?.total || 0)
}

function typeLabel(type: string) {
  return { er: 'ER', flow: 'Flow', class: 'Class' }[type] || type
}

async function handleToTemplate() {
  if (!selectedId.value) {
    return
  }
  await adminApi.toTemplate(selectedId.value)
  ElMessage.success('Chart converted to template')
}
</script>

<style scoped>
.toolbar {
  display: flex;
  gap: 12px;
  align-items: center;
  margin-bottom: 16px;
}

.asset-col {
  margin-bottom: 12px;
}

.asset-thumb {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 120px;
  margin-bottom: 8px;
  color: #999999;
  background: #f5f5f5;
  border-radius: 4px;
}

.asset-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
  border-radius: 4px;
}

.asset-info {
  font-size: 13px;
}

.asset-title {
  margin-bottom: 4px;
  font-weight: 600;
}

.asset-meta {
  margin-top: 4px;
  color: #999999;
  font-size: 12px;
}

.active {
  border: 2px solid #409eff;
}

.pagination {
  display: flex;
  justify-content: flex-end;
  margin-top: 16px;
}
</style>
