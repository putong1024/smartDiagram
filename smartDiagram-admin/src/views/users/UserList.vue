<template>
  <el-card>
    <div class="toolbar">
      <el-input v-model="keyword" placeholder="Search nickname or OpenID" clearable style="width: 280px" />
      <el-button @click="loadUsers">Search</el-button>
    </div>

    <el-table v-loading="loading" :data="users" stripe>
      <el-table-column label="Avatar" width="70">
        <template #default="{ row }">
          <el-avatar :size="36" :src="row.avatarUrl" />
        </template>
      </el-table-column>
      <el-table-column prop="nickname" label="Nickname" min-width="120" />
      <el-table-column prop="openid" label="OpenID" width="220">
        <template #default="{ row }">{{ maskOpenid(row.openid) }}</template>
      </el-table-column>
      <el-table-column prop="createdAt" label="Created At" width="180" />
      <el-table-column prop="lastLoginAt" label="Last Login" width="180" />
      <el-table-column prop="chartCount" label="Charts" width="90" />
      <el-table-column prop="status" label="Status" width="100">
        <template #default="{ row }">
          <el-tag :type="row.status === 1 ? 'success' : 'danger'">
            {{ row.status === 1 ? 'Active' : 'Disabled' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="Actions" width="120">
        <template #default="{ row }">
          <el-button size="small" @click="handleToggle(row)">
            {{ row.status === 1 ? 'Disable' : 'Enable' }}
          </el-button>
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
        @current-change="loadUsers"
      />
    </div>
  </el-card>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { adminApi } from '@/api/modules/admin'

interface UserItem {
  id: number
  nickname: string
  avatarUrl?: string
  openid?: string
  createdAt?: string
  lastLoginAt?: string
  chartCount?: number
  status: number
}

const users = ref<UserItem[]>([])
const loading = ref(false)
const keyword = ref('')
const page = ref(1)
const total = ref(0)

onMounted(() => {
  loadUsers()
})

function extractRecords(data: Record<string, unknown> | undefined) {
  if (!data) {
    return []
  }
  return (data.records as UserItem[] | undefined) || (data.list as UserItem[] | undefined) || []
}

async function loadUsers() {
  loading.value = true
  try {
    const result = await adminApi.getUsers({
      keyword: keyword.value,
      page: page.value,
      size: 20,
    })
    users.value = extractRecords(result.data as any)
    total.value = Number((result.data as any)?.total || 0)
  } finally {
    loading.value = false
  }
}

function maskOpenid(openid?: string) {
  if (!openid) {
    return ''
  }
  return `${openid.slice(0, 6)}****${openid.slice(-4)}`
}

async function handleToggle(row: UserItem) {
  const nextStatus = row.status === 1 ? 2 : 1
  await adminApi.updateUserStatus(row.id, nextStatus)
  row.status = nextStatus
  ElMessage.success(nextStatus === 1 ? 'User enabled' : 'User disabled')
}
</script>

<style scoped>
.toolbar {
  display: flex;
  gap: 12px;
  margin-bottom: 16px;
}

.pagination {
  display: flex;
  justify-content: flex-end;
  margin-top: 16px;
}
</style>
