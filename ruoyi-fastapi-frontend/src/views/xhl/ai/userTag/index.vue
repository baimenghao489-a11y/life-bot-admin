<template>
  <div class="app-container">
    <el-tabs v-model="activeTab" @tab-change="onTabChange">
      <!-- 标签定义 -->
      <el-tab-pane label="标签管理" name="tags">
        <el-row :gutter="16">
          <el-col :span="16">
            <el-card header="标签列表">
              <div class="toolbar mb8">
                <el-button type="primary" icon="Plus" @click="handleAdd" v-hasPermi="['xhl:ai:userTag:add']">新增标签</el-button>
                <el-input v-model="tagSearch" placeholder="搜索标签名" clearable style="width: 200px; margin-left: 12px" @input="filterTags" />
              </div>
              <el-table :data="filteredTags" stripe>
                <el-table-column label="ID" prop="id" width="60" />
                <el-table-column label="名称" width="120">
                  <template #default="scope">
                    <el-tag :color="scope.row.color" effect="dark" style="color: white; border: none">{{ scope.row.name }}</el-tag>
                  </template>
                </el-table-column>
                <el-table-column label="分类" prop="category" width="100" />
                <el-table-column label="说明" prop="description" :show-overflow-tooltip="true" />
                <el-table-column label="系统" prop="isSystem" width="60" align="center">
                  <template #default="scope">
                    <el-tag v-if="scope.row.isSystem" type="info" size="small">预设</el-tag>
                    <el-tag v-else type="success" size="small">自定义</el-tag>
                  </template>
                </el-table-column>
                <el-table-column label="使用次数" width="100" align="center">
                  <template #default="scope">
                    <el-tag effect="plain">{{ getTagCount(scope.row.id) }}</el-tag>
                  </template>
                </el-table-column>
                <el-table-column label="操作" align="center" width="160">
                  <template #default="scope">
                    <el-button link type="primary" @click="handleViewUsers(scope.row)">查看用户</el-button>
                    <el-button link type="primary" @click="handleEdit(scope.row)" v-hasPermi="['xhl:ai:userTag:edit']">编辑</el-button>
                    <el-button link type="danger" @click="handleDelete(scope.row)" v-hasPermi="['xhl:ai:userTag:remove']" :disabled="scope.row.isSystem === 1">删除</el-button>
                  </template>
                </el-table-column>
              </el-table>
            </el-card>
          </el-col>
          <el-col :span="8">
            <el-card header="分布统计">
              <div v-if="!stats.length" class="empty">暂无数据</div>
              <div v-for="s in stats" :key="s.tagId" class="stat-row">
                <div class="stat-label">
                  <el-tag :color="s.color" effect="dark" style="color: white; border: none">{{ s.tagName }}</el-tag>
                </div>
                <div class="stat-bar">
                  <el-progress
                    :percentage="calcPercent(s.userCount)"
                    :show-text="false"
                    :stroke-width="14"
                    :color="s.color"
                  />
                </div>
                <div class="stat-value">{{ s.userCount }}</div>
              </div>
            </el-card>
          </el-col>
        </el-row>
      </el-tab-pane>

      <!-- 标签下用户 -->
      <el-tab-pane label="标签用户" name="users">
        <el-card v-if="selectedTag">
          <template #header>
            <div>
              <el-tag :color="selectedTag.color" effect="dark" style="color: white; border: none; margin-right: 12px">
                {{ selectedTag.name }}
              </el-tag>
              <span>共 {{ tagUsers.length }} 个用户</span>
              <el-button link style="margin-left: 12px" @click="activeTab = 'tags'">返回</el-button>
            </div>
          </template>
          <el-table :data="tagUsers" stripe>
            <el-table-column label="用户ID" prop="userId" />
            <el-table-column label="来源" prop="source" width="100">
              <template #default="scope">
                <el-tag :type="scope.row.source === 'ai' ? 'warning' : 'info'" size="small">{{ scope.row.source }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="置信度" prop="confidence" width="120">
              <template #default="scope">{{ (scope.row.confidence * 100).toFixed(0) }}%</template>
            </el-table-column>
            <el-table-column label="打标时间" prop="taggedAt" width="180">
              <template #default="scope">{{ parseTime(scope.row.taggedAt) }}</template>
            </el-table-column>
            <el-table-column label="操作" align="center" width="100">
              <template #default="scope">
                <el-button link type="danger" @click="handleUntagUser(scope.row)" v-hasPermi="['xhl:ai:userTag:remove']">取消</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
        <el-empty v-else description="请先选择标签" />
      </el-tab-pane>
    </el-tabs>

    <!-- 新增/编辑对话框 -->
    <el-dialog :title="dialogTitle" v-model="open" width="500px" append-to-body>
      <el-form :model="form" :rules="rules" ref="formRef" label-width="80px">
        <el-form-item label="名称" prop="name">
          <el-input v-model="form.name" />
        </el-form-item>
        <el-form-item label="颜色" prop="color">
          <el-color-picker v-model="form.color" />
        </el-form-item>
        <el-form-item label="分类" prop="category">
          <el-select v-model="form.category" style="width: 100%">
            <el-option label="用户" value="user" />
            <el-option label="健康" value="health" />
            <el-option label="兴趣" value="interest" />
            <el-option label="生活方式" value="lifestyle" />
          </el-select>
        </el-form-item>
        <el-form-item label="说明" prop="description">
          <el-input v-model="form.description" type="textarea" :rows="2" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="open = false">取 消</el-button>
        <el-button type="primary" @click="submitForm">确 定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup name="XhlUserTag">
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { listTags, getTagStats, getUsersByTag, addTag, updateTag, deleteTag, untagUser } from '@/api/xhl/userTag'

const activeTab = ref('tags')
const tags = ref([])
const stats = ref([])
const tagSearch = ref('')
const selectedTag = ref(null)
const tagUsers = ref([])

const open = ref(false)
const dialogTitle = ref('新增标签')
const form = reactive({ id: undefined, name: '', color: '#409EFF', category: 'user', description: '' })
const formRef = ref(null)
const rules = {
  name: [{ required: true, message: '请输入标签名', trigger: 'blur' }]
}

const filteredTags = computed(() => {
  if (!tagSearch.value) return tags.value
  const k = tagSearch.value.toLowerCase()
  return tags.value.filter(t => t.name.toLowerCase().includes(k))
})

function getTagCount(tagId) {
  const s = stats.value.find(x => x.tagId === tagId)
  return s ? s.userCount : 0
}

function calcPercent(count) {
  const max = Math.max(...stats.value.map(s => s.userCount), 1)
  return Math.min(100, Math.round((count / max) * 100))
}

async function loadTags() {
  const res = await listTags({})
  tags.value = res.data || []
}
async function loadStats() {
  const res = await getTagStats()
  stats.value = res.data || []
}
async function loadData() {
  await Promise.all([loadTags(), loadStats()])
}

function onTabChange(tab) {
  if (tab === 'users' && !selectedTag.value) {
    // 不自动跳转
  }
}

function filterTags() {}

function handleAdd() {
  form.id = undefined
  form.name = ''
  form.color = '#409EFF'
  form.category = 'user'
  form.description = ''
  dialogTitle.value = '新增标签'
  open.value = true
}

function handleEdit(row) {
  form.id = row.id
  form.name = row.name
  form.color = row.color
  form.category = row.category
  form.description = row.description
  dialogTitle.value = '编辑标签'
  open.value = true
}

async function submitForm() {
  try { await formRef.value.validate() } catch { return }
  try {
    if (form.id) {
      await updateTag(form.id, { name: form.name, color: form.color, category: form.category, description: form.description })
      ElMessage.success('编辑成功')
    } else {
      await addTag({ name: form.name, color: form.color, category: form.category, description: form.description })
      ElMessage.success('新增成功')
    }
    open.value = false
    loadData()
  } catch (e) {
    ElMessage.error('保存失败: ' + (e.message || e))
  }
}

async function handleDelete(row) {
  try {
    await ElMessageBox.confirm(`确认删除「${row.name}」?`, '提示', { type: 'warning' })
  } catch { return }
  try {
    await deleteTag(row.id)
    ElMessage.success('已删除')
    loadData()
  } catch (e) {
    ElMessage.error('删除失败: ' + (e.message || e))
  }
}

async function handleViewUsers(row) {
  selectedTag.value = row
  activeTab.value = 'users'
  try {
    const res = await getUsersByTag(row.id, 200)
    tagUsers.value = res.data || []
  } catch (e) {
    ElMessage.error('加载用户失败')
  }
}

async function handleUntagUser(row) {
  try {
    await untagUser(row.userId, selectedTag.value.id)
    ElMessage.success('已取消')
    tagUsers.value = tagUsers.value.filter(u => u.userId !== row.userId)
    loadStats()
  } catch (e) {
    ElMessage.error('操作失败')
  }
}

function parseTime(t) {
  if (!t) return '-'
  return new Date(t).toLocaleString('zh-CN')
}

onMounted(loadData)
</script>

<style scoped>
.toolbar { display: flex; align-items: center; }
.empty { text-align: center; color: #909399; padding: 40px 0; }
.stat-row {
  display: flex;
  align-items: center;
  margin-bottom: 12px;
  gap: 8px;
}
.stat-label { width: 90px; }
.stat-bar { flex: 1; }
.stat-value {
  width: 50px;
  text-align: right;
  font-weight: 600;
  color: #303133;
}
</style>
