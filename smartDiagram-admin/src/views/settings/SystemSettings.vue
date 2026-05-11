<template>
  <div class="settings-page">
    <el-card v-loading="loading">
      <template #header>Render Settings</template>
      <el-form :model="renderConfig" label-width="160px">
        <el-form-item label="Timeout (seconds)">
          <el-input-number v-model="renderConfig.timeout" :min="5" :max="120" />
        </el-form-item>
        <el-form-item label="Max concurrency">
          <el-input-number v-model="renderConfig.maxConcurrency" :min="1" :max="20" />
        </el-form-item>
        <el-form-item label="Default DPI">
          <el-input-number v-model="renderConfig.defaultDpi" :min="72" :max="600" />
        </el-form-item>
      </el-form>
    </el-card>

    <el-card class="settings-card">
      <template #header>OSS Settings</template>
      <el-form :model="ossConfig" label-width="160px">
        <el-form-item label="Bucket">
          <el-input v-model="ossConfig.bucket" placeholder="oss-bucket-name" />
        </el-form-item>
        <el-form-item label="Endpoint">
          <el-input v-model="ossConfig.endpoint" placeholder="oss-cn-hangzhou.aliyuncs.com" />
        </el-form-item>
        <el-form-item label="CDN domain">
          <el-input v-model="ossConfig.cdnDomain" placeholder="https://cdn.example.com" />
        </el-form-item>
      </el-form>
    </el-card>

    <el-alert
      v-if="saveMessage"
      class="settings-alert"
      :type="saveMessageType"
      :closable="false"
      :title="saveMessage"
    />

    <div class="actions">
      <el-button type="primary" :loading="saving" @click="handleSave">Save</el-button>
      <el-button @click="loadSettings">Reset</el-button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { adminApi } from '@/api/modules/admin'

interface RenderConfig {
  timeout: number
  maxConcurrency: number
  defaultDpi: number
}

interface OssConfig {
  bucket: string
  endpoint: string
  cdnDomain: string
}

const loading = ref(false)
const saving = ref(false)
const saveMessage = ref('')
const saveMessageType = ref<'success' | 'warning' | 'info'>('info')

const renderConfig = reactive<RenderConfig>({
  timeout: 30,
  maxConcurrency: 5,
  defaultDpi: 300,
})

const ossConfig = reactive<OssConfig>({
  bucket: '',
  endpoint: '',
  cdnDomain: '',
})

onMounted(() => {
  loadSettings()
})

async function loadSettings() {
  loading.value = true
  saveMessage.value = ''
  try {
    const result = await adminApi.getSettings()
    const data = result.data as Record<string, any>
    if (data.render) {
      renderConfig.timeout = data.render.timeout ?? 30
      renderConfig.maxConcurrency = data.render.maxConcurrency ?? 5
      renderConfig.defaultDpi = data.render.defaultDpi ?? 300
    }
    if (data.oss) {
      ossConfig.bucket = data.oss.bucket ?? ''
      ossConfig.endpoint = data.oss.endpoint ?? ''
      ossConfig.cdnDomain = data.oss.cdnDomain ?? ''
    }
  } catch {
    saveMessage.value = 'Failed to load settings — using defaults'
    saveMessageType.value = 'warning'
  } finally {
    loading.value = false
  }
}

async function handleSave() {
  saving.value = true
  saveMessage.value = ''
  try {
    await adminApi.updateSettings({
      render: { ...renderConfig },
      oss: { ...ossConfig },
    })
    saveMessage.value = 'Settings saved'
    saveMessageType.value = 'success'
  } catch {
    saveMessage.value = 'Failed to save settings'
    saveMessageType.value = 'warning'
  } finally {
    saving.value = false
  }
}
</script>

<style scoped>
.settings-page {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.settings-card {
  margin-top: 0;
}

.settings-alert {
  margin-top: 0;
}

.actions {
  display: flex;
  gap: 12px;
}
</style>
