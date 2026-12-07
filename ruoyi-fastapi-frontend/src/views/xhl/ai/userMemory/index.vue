<template>
  <div class="app-container">
    <!-- 搜索用户 -->
    <el-card class="mb8">
      <el-form :inline="true">
        <el-form-item label="用户ID">
          <el-input v-model="searchUserId" placeholder="mock_xxx / wx_xxx" style="width: 240px" @keyup.enter="loadData" clearable />
        </el-form-item>
        <el-form-item label="分类">
          <el-select v-model="searchCategory" placeholder="全部分类" clearable style="width: 160px">
            <el-option label="基础档案" value="profile" />
            <el-option label="健康" value="health" />
            <el-option label="偏好" value="preference" />
            <el-option label="关系" value="relationship" />
            <el-option label="历史" value="history" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" icon="Search" @click="loadData">查询</el-button>
        </el-form-item>
        <el-form-item>
          <el-button type="success" icon="MagicStick" @click="extractDialog = true" :disabled="!searchUserId">AI 提取</el-button>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" icon="Plus" @click="handleAdd" :disabled="!searchUserId">新增记忆</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 统计 -->
    <el-row :gutter="16" class="mb8" v-if="memories.length">
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-label">总记忆数</div>
            <div class="stat-value">{{ memories.length }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-label">档案</div>
            <div class="stat-value">{{ countByCategory('profile') }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-label">健康</div>
            <div class="stat-value">{{ countByCategory('health') }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-label">偏好</div>
            <div class="stat-value">{{ countByCategory('preference') }}</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 表格 -->
    <el-card header="用户记忆列表">
      <div v-if="!searchUserId" class="empty">请先输入用户ID</div>
      <el-table v-else :data="memories" stripe>
        <el-table-column label="ID" prop="id" width="60" />
        <el-table-column label="分类" prop="category" width="100">
          <template #default="scope">
            <el-tag :type="categoryTagType(scope.row.category)" size="small">{{ categoryLabel(scope.row.category) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="键" prop="memoryKey" width="180">
          <template #default="scope">
            <code>{{ scope.row.memoryKey }}</code>
          </template>
        </el-table-column>
        <el-table-column label="值" prop="memoryValue" :show-overflow-tooltip="true" />
        <el-table-column label="来源" prop="source" width="100">
          <template #default="scope">
            <el-tag :type="sourceTagType(scope.row.source)" size="small">{{ scope.row.source }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="置信度" prop="confidence" width="100">
          <template #default="scope">{{ (scope.row.confidence * 100).toFixed(0) }}%</template>
        </el-table-column>
        <el-table-column label="更新时间" prop="updatedAt" width="180">
          <template #default="scope">{{ parseTime(scope.row.updatedAt) }}</template>
        </el-table-column>
        <el-table-column label="操作" align="center" width="160">
          <template #default="scope">
            <el-button link type="primary" @click="handleEdit(scope.row)">编辑</el-button>
            <el-button link type="danger" @click="handleDelete(scope.row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 新增/编辑 -->
    <el-dialog :title="dialogTitle" v-model="open" width="500px" append-to-body>
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="用户ID" prop="userId">
          <el-input v-model="form.userId" :disabled="!!form.id" />
        </el-form-item>
        <el-form-item label="分类" prop="category">
          <el-select v-model="form.category" style="width: 100%">
            <el-option label="基础档案" value="profile" />
            <el-option label="健康" value="health" />
            <el-option label="偏好" value="preference" />
            <el-option label="关系" value="relationship" />
            <el-option label="历史" value="history" />
          </el-select>
        </el-form-item>
        <el-form-item label="记忆键" prop="memoryKey">
          <el-select v-model="form.memoryKey" filterable allow-create style="width: 100%" :disabled="!!form.id">
            <el-option v-for="k in allowedKeys" :key="k" :label="k" :value="k" />
          </el-select>
        </el-form-item>
        <el-form-item label="值" prop="memoryValue">
          <el-input v-model="form.memoryValue" type="textarea" :rows="3" />
        </el-form-item>
        <el-form-item label="来源" prop="source">
          <el-select v-model="form.source" style="width: 100%">
            <el-option label="手动" value="manual" />
            <el-option label="AI" value="extracted" />
            <el-option label="自动" value="auto" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="open = false">取 消</el-button>
        <el-button type="primary" @click="submitForm">确 定</el-button>
      </template>
    </el-dialog>

    <!-- AI 提取 -->
    <el-dialog title="AI 提取记忆" v-model="extractDialog" width="600px" append-to-body>
      <el-form label-width="100px">
        <el-form-item label="用户ID">
          <el-input v-model="searchUserId" disabled />
        </el-form-item>
        <el-form-item label="对话内容">
          <el-input v-model="extractText" type="textarea" :rows="6" placeholder="把最近一次对话的 user/assistant 消息都贴进来，AI 会自动提取关键记忆" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="extractDialog = false">取 消</el-button>
        <el-button type="primary" :loading="extracting" @click="doExtract">开始提取</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup name="XhlUserMemory">
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { listUserMemories, getAllowedKeys, addMemory, updateMemory, deleteMemory, extractMemories } from '@/api/xhl/userMemory'

const searchUserId = ref('')
const searchCategory = ref('')
const memories = ref([])
const allowedKeys = ref([])

const open = ref(false)
const dialogTitle = ref('新增记忆')
const form = reactive({ id: undefined, userId: '', category: 'profile', memoryKey: '', memoryValue: '', source: 'manual', confidence: 1.0 })
const formRef = ref(null)
const rules = {
  userId: [{ required: true, message: '请输入用户ID', trigger: 'blur' }],
  memoryKey: [{ required: true, message: '请选择记忆键', trigger: 'change' }],
  memoryValue: [{ required: true, message: '请输入值', trigger: 'blur' }]
}

const extractDialog = ref(false)
const extractText = ref('')
const extracting = ref(false)

const categoryLabelMap = { profile: '档案', health: '健康', preference: '偏好', relationship: '关系', history: '历史' }
const categoryTagTypeMap = { profile: '', health: 'danger', preference: 'success', relationship: 'warning', history: 'info' }
const sourceTagTypeMap = { manual: 'info', extracted: 'warning', auto: 'success' }

function categoryLabel(c) { return categoryLabelMap[c] || c }
function categoryTagType(c) { return categoryTagTypeMap[c] || '' }
function sourceTagType(s) { return sourceTagTypeMap[s] || 'info' }

function countByCategory(c) {
  return memories.value.filter(m => m.category === c).length
}

async function loadData() {
  if (!searchUserId.value) {
    memories.value = []
    return
  }
  try {
    const res = await listUserMemories(searchUserId.value, searchCategory.value || undefined)
    memories.value = res.data || []
  } catch (e) {
    console.error('加载记忆失败', e)
  }
}

async function loadAllowedKeys() {
  try {
    const res = await getAllowedKeys()
    allowedKeys.value = res.data || []
  } catch (e) {
    console.error('加载白名单失败', e)
  }
}

function handleAdd() {
  Object.assign(form, { id: undefined, userId: searchUserId.value, category: 'profile', memoryKey: '', memoryValue: '', source: 'manual', confidence: 1.0 })
  dialogTitle.value = '新增记忆'
  open.value = true
}

function handleEdit(row) {
  Object.assign(form, { ...row })
  dialogTitle.value = '编辑记忆'
  open.value = true
}

async function submitForm() {
  try { await formRef.value.validate() } catch { return }
  try {
    if (form.id) {
      await updateMemory(form.id, { category: form.category, memoryValue: form.memoryValue, source: form.source })
      ElMessage.success('编辑成功')
    } else {
      await addMemory({ userId: form.userId, category: form.category, memoryKey: form.memoryKey, memoryValue: form.memoryValue, source: form.source })
      ElMessage.success('新增成功')
    }
    open.value = false
    loadData()
  } catch (e) {
    ElMessage.error('保存失败: ' + (e?.data?.message || e?.message || e))
  }
}

async function handleDelete(row) {
  try {
    await ElMessageBox.confirm(`确认删除「${row.memoryKey}」?`, '提示', { type: 'warning' })
  } catch { return }
  try {
    await deleteMemory(row.id)
    ElMessage.success('已删除')
    loadData()
  } catch (e) {
    ElMessage.error('删除失败')
  }
}

async function doExtract() {
  if (!extractText.value.trim()) {
    ElMessage.warning('请输入对话内容')
    return
  }
  extracting.value = true
  try {
    // 拆分行，每行算一条消息
    const messages = extractText.value.split('\n').filter(l => l.trim())
    const res = await extractMemories(searchUserId.value, messages)
    ElMessage.success(`已提取 ${res.data?.count || 0} 条记忆`)
    extractDialog.value = false
    extractText.value = ''
    loadData()
  } catch (e) {
    ElMessage.error('提取失败: ' + (e?.data?.message || e?.message || e))
  } finally {
    extracting.value = false
  }
}

function parseTime(t) {
  if (!t) return '-'
  return new Date(t).toLocaleString('zh-CN')
}

onMounted(loadAllowedKeys)
</script>

<style scoped>
.mb8 { margin-bottom: 16px; }
.stat-card { text-align: center; padding: 8px 0; }
.stat-label { font-size: 13px; color: #909399; margin-bottom: 8px; }
.stat-value { font-size: 28px; font-weight: 600; color: #303133; }
.empty { text-align: center; color: #909399; padding: 40px 0; }
</style>
