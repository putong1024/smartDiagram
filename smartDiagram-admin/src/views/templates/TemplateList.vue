<template>
  <div class="template-list">
    <el-card>
      <div class="toolbar">
        <el-select v-model="filterType" placeholder="Chart type" clearable style="width: 160px">
          <el-option label="ER" value="er" />
          <el-option label="Flow" value="flow" />
          <el-option label="Class" value="class" />
        </el-select>
        <el-input v-model="keyword" placeholder="Search template name" clearable style="width: 220px" />
        <el-button @click="loadTemplates">Search</el-button>
        <el-button type="primary" @click="openCreateDialog">New Template</el-button>
      </div>

      <el-table v-loading="loading" :data="templates" stripe style="width: 100%">
        <el-table-column type="index" label="#" width="70" />
        <el-table-column prop="name" label="Template Name" min-width="180" />
        <el-table-column prop="chartType" label="Type" width="110">
          <template #default="{ row }">
            <el-tag :type="typeTag(row.chartType)">{{ typeLabel(row.chartType) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="description" label="Description" min-width="220" show-overflow-tooltip />
        <el-table-column prop="useCount" label="Uses" width="100" />
        <el-table-column prop="status" label="Status" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : 'info'">
              {{ row.status === 1 ? 'Enabled' : 'Disabled' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="Actions" width="180">
          <template #default="{ row }">
            <el-button size="small" @click="handleEdit(row)">Edit</el-button>
            <el-button size="small" type="danger" @click="handleDelete(row.id)">Delete</el-button>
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
          @current-change="loadTemplates"
        />
      </div>
    </el-card>

    <el-dialog v-model="showDialog" :title="dialogTitle" width="640px">
      <el-form :model="form" label-width="100px">
        <el-form-item label="Name">
          <el-input v-model="form.name" />
        </el-form-item>
        <el-form-item label="Chart Type">
          <el-select v-model="form.chartType" style="width: 100%">
            <el-option label="ER" value="er" />
            <el-option label="Flow" value="flow" />
            <el-option label="Class" value="class" />
          </el-select>
        </el-form-item>
        <el-form-item label="Description">
          <el-input v-model="form.description" type="textarea" :rows="3" />
        </el-form-item>
        <el-form-item label="Source Data">
          <el-input v-model="form.sourceData" type="textarea" :rows="8" placeholder="IR JSON or source data" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showDialog = false">Cancel</el-button>
        <el-button type="primary" @click="handleSave">Save</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { adminApi } from '@/api/modules/admin'

interface TemplateItem {
  id?: number
  name: string
  chartType: string
  description?: string
  sourceData?: string
  useCount?: number
  status?: number
}

const templates = ref<TemplateItem[]>([])
const loading = ref(false)
const filterType = ref('')
const keyword = ref('')
const page = ref(1)
const total = ref(0)
const showDialog = ref(false)
const editingId = ref<number | null>(null)
const form = ref<TemplateItem>({
  name: '',
  chartType: '',
  description: '',
  sourceData: '',
  status: 1,
})

const dialogTitle = computed(() => (editingId.value ? 'Edit Template' : 'New Template'))

onMounted(() => {
  loadTemplates()
})

function resetForm() {
  editingId.value = null
  form.value = {
    name: '',
    chartType: '',
    description: '',
    sourceData: '',
    status: 1,
  }
}

function extractRecords(data: Record<string, unknown> | undefined) {
  if (!data) {
    return []
  }
  return (data.records as TemplateItem[] | undefined) || (data.list as TemplateItem[] | undefined) || []
}

async function loadTemplates() {
  loading.value = true
  try {
    const result = await adminApi.getTemplates({
      type: filterType.value,
      keyword: keyword.value,
      page: page.value,
      size: 20,
    })
    templates.value = extractRecords(result.data as any)
    total.value = Number((result.data as any)?.total || 0)
  } finally {
    loading.value = false
  }
}

function openCreateDialog() {
  resetForm()
  showDialog.value = true
}

function typeTag(type: string) {
  return { er: 'primary', flow: 'success', class: 'warning' }[type] || 'info'
}

function typeLabel(type: string) {
  return { er: 'ER', flow: 'Flow', class: 'Class' }[type] || type
}

function handleEdit(row: TemplateItem) {
  editingId.value = row.id || null
  form.value = { ...row }
  showDialog.value = true
}

async function handleDelete(id?: number) {
  if (!id) {
    return
  }
  await ElMessageBox.confirm('Delete this template?', 'Confirm', { type: 'warning' })
  await adminApi.deleteTemplate(id)
  ElMessage.success('Template deleted')
  await loadTemplates()
}

async function handleSave() {
  if (!form.value.name || !form.value.chartType) {
    ElMessage.warning('Name and chart type are required')
    return
  }

  if (editingId.value) {
    await adminApi.updateTemplate(editingId.value, form.value as unknown as Record<string, unknown>)
    ElMessage.success('Template updated')
  } else {
    await adminApi.createTemplate(form.value as unknown as Record<string, unknown>)
    ElMessage.success('Template created')
  }

  showDialog.value = false
  await loadTemplates()
}
</script>

<style scoped>
.toolbar {
  display: flex;
  gap: 12px;
  align-items: center;
  margin-bottom: 16px;
}

.pagination {
  display: flex;
  justify-content: flex-end;
  margin-top: 16px;
}
</style>
