<template>
  <div class="generate-page">
    <div class="page-header">
      <el-button text @click="$router.back()">← 返回</el-button>
      <h2>{{ pageTitle }}</h2>
      <p class="page-desc">{{ pageDesc }}</p>
    </div>

    <div class="generate-card">
      <el-input
        v-model="inputText"
        :type="'textarea'"
        :placeholder="placeholder"
        :rows="12"
        class="input-area"
      />
      <div class="actions">
        <el-button @click="insertExample">填入示例</el-button>
        <el-button type="primary" :loading="generating" @click="handleGenerate" size="large">
          生成图表
        </el-button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { webApi } from '@/api/modules/web'

const route = useRoute()
const router = useRouter()
const inputText = ref('')
const generating = ref(false)

const chartType = computed(() => (route.params.type as string) || 'er')
const templateId = computed(() => route.query.templateId ? Number(route.query.templateId) : undefined)

const pageTitle = computed(() => ({
  er: 'SQL 转 ER 图',
  flow: '文本转流程图',
  class: '代码转类图',
}[chartType.value] || '生成图表'))

const pageDesc = computed(() => ({
  er: '粘贴 CREATE TABLE 语句，自动生成实体关系图',
  flow: '描述流程步骤，使用 -> 连接，{判断} 表示分支',
  class: '粘贴 Java 源代码，自动生成 UML 类图',
}[chartType.value] || ''))

const placeholder = computed(() => ({
  er: 'CREATE TABLE `user` (\n  `id` BIGINT NOT NULL AUTO_INCREMENT,\n  `name` VARCHAR(64) NOT NULL,\n  PRIMARY KEY (`id`)\n);\n\nCREATE TABLE `order` (\n  `id` BIGINT NOT NULL AUTO_INCREMENT,\n  `user_id` BIGINT NOT NULL,\n  PRIMARY KEY (`id`)\n);',
  flow: '开始 -> 用户登录 -> 验证身份\n  -> {是否通过?} -> [是] 进入首页 -> 结束\n                  / [否] 显示错误 -> 重试 -> 用户登录',
  class: 'public class User {\n    private Long id;\n    private String name;\n    public String getName() { return name; }\n}',
}[chartType.value] || ''))

const examples: Record<string, string> = {
  er: 'CREATE TABLE `user` (\n  `id` BIGINT NOT NULL AUTO_INCREMENT,\n  `name` VARCHAR(64) NOT NULL,\n  `email` VARCHAR(128) DEFAULT NULL,\n  `status` TINYINT DEFAULT 1,\n  PRIMARY KEY (`id`)\n);\n\nCREATE TABLE `order` (\n  `id` BIGINT NOT NULL AUTO_INCREMENT,\n  `user_id` BIGINT NOT NULL,\n  `amount` DECIMAL(10,2) NOT NULL,\n  PRIMARY KEY (`id`)\n);',
  flow: '开始 -> 用户登录 -> 验证身份\n  -> {是否通过?} -> [是] 进入首页 -> 结束\n                  / [否] 显示错误 -> 重试 -> 用户登录',
  class: 'public class User {\n    private Long id;\n    private String name;\n    private String email;\n    public String getName() { return name; }\n    public void setName(String name) { this.name = name; }\n}\n\npublic interface UserService {\n    User findById(Long id);\n    void createUser(User user);\n}\n\npublic class UserServiceImpl implements UserService {\n    public User findById(Long id) { return null; }\n    public void createUser(User user) {}\n}',
}

function insertExample() {
  inputText.value = examples[chartType.value] || ''
}

async function handleGenerate() {
  const trimmed = inputText.value.trim()
  if (!trimmed) {
    ElMessage.warning('请输入内容')
    return
  }
  generating.value = true
  try {
    const result = await webApi.generateChart(chartType.value, trimmed, templateId.value)
    ElMessage.success('生成成功')
    router.push(`/charts/${result.id}`)
  } catch (e: any) {
    ElMessage.error(e.message || '生成失败')
  } finally {
    generating.value = false
  }
}
</script>

<style scoped>
.generate-page {
  max-width: 800px;
  margin: 0 auto;
}

.page-header {
  margin-bottom: 24px;
}

.page-header h2 {
  font-size: 22px;
  font-weight: 700;
  margin-top: 8px;
}

.page-desc {
  margin-top: 4px;
  font-size: 14px;
  color: #909399;
}

.generate-card {
  background: #fff;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.06);
}

.input-area :deep(.el-textarea__inner) {
  font-family: 'SF Mono', 'Fira Code', 'Consolas', monospace;
  font-size: 14px;
  line-height: 1.6;
}

.actions {
  display: flex;
  justify-content: space-between;
  margin-top: 16px;
}
</style>
