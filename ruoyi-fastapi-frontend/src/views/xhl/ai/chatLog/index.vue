<template>
  <div class="app-container">
    <!-- 搜索栏 -->
    <el-form :model="queryParams" ref="queryRef" :inline="true" v-show="showSearch" label-width="80px">
      <el-form-item label="用户ID" prop="userId">
        <el-input
          v-model="queryParams.userId"
          placeholder="mock_xxx / wx_xxx"
          clearable
          style="width: 200px"
          @keyup.enter="handleQuery"
        />
      </el-form-item>
      <el-form-item label="关键词" prop="keyword">
        <el-input
          v-model="queryParams.keyword"
          placeholder="搜索标题/首条消息"
          clearable
          style="width: 240px"
          @keyup.enter="handleQuery"
        />
      </el-form-item>
      <el-form-item label="时间范围" style="width: 308px">
        <el-date-picker
          v-model="dateRange"
          value-format="YYYY-MM-DD"
          type="daterange"
          range-separator="-"
          start-placeholder="开始日期"
          end-placeholder="结束日期"
        />
      </el-form-item>
      <el-form-item>
        <el-button type="primary" icon="Search" @click="handleQuery">搜索</el-button>
        <el-button icon="Refresh" @click="resetQuery">重置</el-button>
      </el-form-item>
    </el-form>

    <!-- 总览卡片 -->
    <el-row :gutter="16" class="mb8" v-if="overview.totalSessions !== undefined">
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-label">总会话数</div>
            <div class="stat-value">{{ overview.totalSessions }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-label">总消息数</div>
            <div class="stat-value">{{ overview.totalMessages }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-label">独立用户</div>
            <div class="stat-value">{{ overview.distinctUsers }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-label">平均对话轮次</div>
            <div class="stat-value">
              {{ overview.totalSessions ? (overview.totalMessages / overview.totalSessions).toFixed(1) : '0' }}
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 工具栏 -->
    <el-row :gutter="10" class="mb8">
      <el-col :span="1.5">
        <el-button
          type="danger"
          plain
          icon="Delete"
          :disabled="multiple"
          @click="handleDelete"
          v-hasPermi="['xhl:ai:chat:remove']"
        >删除</el-button>
      </el-col>
      <right-toolbar v-model:showSearch="showSearch" @queryTable="getList" />
    </el-row>

    <!-- 表格 -->
    <el-table
      ref="sessionRef"
      v-loading="loading"
      :data="sessionList"
      @selection-change="handleSelectionChange"
    >
      <el-table-column type="selection" width="50" align="center" />
      <el-table-column label="会话ID" align="center" prop="conversationId" width="180" :show-overflow-tooltip="true" />
      <el-table-column label="用户ID" align="center" prop="userId" width="140" :show-overflow-tooltip="true">
        <template #default="scope">
          <el-link type="primary" :underline="false" @click="goUserTokenUsage(scope.row)">
            {{ scope.row.userId }}
          </el-link>
        </template>
      </el-table-column>
      <el-table-column label="用户昵称" align="center" prop="userNickname" width="120" :show-overflow-tooltip="true" />
      <el-table-column label="标题" align="center" prop="title" :show-overflow-tooltip="true" />
      <el-table-column label="场景" align="center" prop="scene" width="80" />
      <el-table-column label="消息数" align="center" prop="messageCount" width="80" />
      <el-table-column label="Token" align="center" prop="totalTokens" width="100">
        <template #default="scope">{{ formatNum(scope.row.totalTokens || 0) }}</template>
      </el-table-column>
      <el-table-column label="费用 (元)" align="center" prop="costCny" width="110">
        <template #default="scope">
          <span :class="(scope.row.costCny || 0) > 0.1 ? 'cost-high' : ''">
            ¥ {{ (scope.row.costCny || 0).toFixed(4) }}
          </span>
        </template>
      </el-table-column>
      <el-table-column label="首条消息" align="center" prop="firstMessage" :show-overflow-tooltip="true" />
      <el-table-column label="最后消息" align="center" prop="lastMessageAt" width="170">
        <template #default="scope">
          <span>{{ parseTime(scope.row.lastMessageAt) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="操作" align="center" class-name="small-padding fixed-width" width="160">
        <template #default="scope">
          <el-button link type="primary" icon="View" @click="handleView(scope.row)" v-hasPermi="['xhl:ai:chat:query']">详情</el-button>
          <el-button link type="primary" icon="Delete" @click="handleDeleteOne(scope.row)" v-hasPermi="['xhl:ai:chat:remove']">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <pagination
      v-show="total > 0"
      :total="total"
      v-model:page="queryParams.pageNum"
      v-model:limit="queryParams.pageSize"
      @pagination="getList"
    />

    <!-- 详情抽屉 -->
    <el-drawer
      v-model="open"
      :title="detailTitle"
      direction="rtl"
      size="60%"
      :before-close="handleClose"
    >
      <div class="detail-meta" v-if="detail.session">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="会话ID">{{ detail.session.conversationId }}</el-descriptions-item>
          <el-descriptions-item label="用户">
            <el-link type="primary" :underline="false" @click="goUserTokenUsage(detail.session)">
              {{ detail.session.userNickname }} ({{ detail.session.userId }})
            </el-link>
          </el-descriptions-item>
          <el-descriptions-item label="场景">{{ detail.session.scene }}</el-descriptions-item>
          <el-descriptions-item label="消息数">{{ detail.session.messageCount }}</el-descriptions-item>
          <el-descriptions-item label="创建时间">{{ parseTime(detail.session.createdAt) }}</el-descriptions-item>
          <el-descriptions-item label="最后消息">{{ parseTime(detail.session.lastMessageAt) }}</el-descriptions-item>
        </el-descriptions>

        <!-- 累计 token / 费用,缺失时全 0 -->
        <el-row :gutter="12" class="token-aggregate" v-if="detail.tokenAggregate">
          <el-col :span="6">
            <div class="agg-card">
              <div class="agg-label">累计 Token</div>
              <div class="agg-value">{{ formatNum(detail.tokenAggregate.totalTokens) }}</div>
              <div class="agg-sub">入 {{ formatNum(detail.tokenAggregate.promptTokens) }} / 出 {{ formatNum(detail.tokenAggregate.completionTokens) }}</div>
            </div>
          </el-col>
          <el-col :span="6">
            <div class="agg-card">
              <div class="agg-label">累计费用</div>
              <div class="agg-value">¥ {{ detail.tokenAggregate.costCny?.toFixed(4) || '0.0000' }}</div>
            </div>
          </el-col>
          <el-col :span="6">
            <div class="agg-card">
              <div class="agg-label">AI 调用次数</div>
              <div class="agg-value">{{ detail.tokenAggregate.callCount || 0 }}</div>
            </div>
          </el-col>
          <el-col :span="6">
            <div class="agg-card">
              <div class="agg-label">累计耗时</div>
              <div class="agg-value">{{ formatDuration(detail.tokenAggregate.totalDurationMs) }}</div>
            </div>
          </el-col>
        </el-row>

        <!-- 推荐商品汇总(始终渲染,空态占位) -->
        <div class="products-block">
          <h3>本会话推荐商品（{{ (detail.products || []).length }}）</h3>
          <el-row :gutter="12" v-if="detail.products && detail.products.length">
            <el-col :span="8" v-for="p in detail.products" :key="p.skuId">
              <div class="product-card">
                <div class="product-name" :title="p.name">{{ p.name || p.skuId }}</div>
                <div class="product-meta">
                  <span class="product-brand">{{ p.brand || '-' }}</span>
                  <span class="product-price">¥ {{ (p.price || 0).toFixed(2) }}</span>
                </div>
                <div class="product-sku">SKU: {{ p.skuId }}</div>
              </div>
            </el-col>
          </el-row>
          <div v-else class="products-empty">
            <el-empty :description="productsEmptyText" :image-size="60" />
          </div>
        </div>
      </div>

      <div class="detail-messages" v-if="detail.messages && detail.messages.length">
        <h3>对话内容</h3>
        <div
          v-for="msg in detail.messages"
          :key="msg.id"
          class="msg-bubble"
          :class="msg.role"
        >
          <div class="msg-role">{{ roleLabel(msg.role) }}</div>
          <div class="msg-content">{{ msg.content }}</div>
          <div class="msg-meta" v-if="msg.role === 'assistant'">
            <span v-if="msg.tokenUsage">Token: {{ msg.tokenUsage.prompt_tokens || 0 }} / {{ msg.tokenUsage.completion_tokens || 0 }}</span>
            <span v-if="msg.durationMs"> 耗时: {{ msg.durationMs }}ms</span>
            <span v-if="msg.productIds && msg.productIds.length"> 商品: {{ msg.productIds.length }} 个</span>
          </div>
          <div class="msg-time">{{ parseTime(msg.createdAt) }}</div>
        </div>
      </div>
      <el-empty v-else description="暂无消息" />
    </el-drawer>
  </div>
</template>

<script setup name="XhlAiChatLog">
import { ref, reactive, onMounted, onActivated, getCurrentInstance, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox, ElNotification } from 'element-plus'
import { listSessions, getSessionDetail, delSession, delSessions, getOverview } from '@/api/xhl/chatLog'

const { proxy } = getCurrentInstance()
const router = useRouter()

// 跳到 tokenUsage 并预填 userId
// 菜单结构: 父=xhl, 子=tokenUsage → 完整路径 /xhl/tokenUsage
function goUserTokenUsage(row) {
  if (!row || !row.userId) return
  router.push({
    path: '/xhl/tokenUsage',
    query: { userId: row.userId, userNickname: row.userNickname || '' }
  })
}

// 列表
const sessionList = ref([])
const loading = ref(true)
const showSearch = ref(true)
const total = ref(0)
const multiple = ref(true)
const selectedIds = ref([])

// 详情
const open = ref(false)
const detail = ref({ session: null, tokenAggregate: null, products: [], messages: [] })
const detailTitle = ref('会话详情')

// 总览
const overview = reactive({})

// 查询
const queryParams = reactive({
  pageNum: 1,
  pageSize: 20,
  userId: undefined,
  keyword: undefined
})

const dateRange = ref([])

function roleLabel(role) {
  return { user: '👤 用户', assistant: '🤖 AI', system: '⚙️ 系统' }[role] || role
}

function formatNum(n) {
  if (!n) return '0'
  if (n >= 10000) return (n / 10000).toFixed(1) + 'w'
  if (n >= 1000) return (n / 1000).toFixed(1) + 'k'
  return String(n)
}

function formatDuration(ms) {
  if (!ms) return '0s'
  const s = Math.round(ms / 1000)
  if (s < 60) return s + 's'
  const m = Math.floor(s / 60)
  const rest = s % 60
  return m + 'm' + (rest ? ' ' + rest + 's' : '')
}

// 商品区空态文案: 区分"后端没字段"和"数据库没推荐"
const productsEmptyText = computed(() => {
  const prods = detail.value?.products
  if (prods === undefined) {
    return '后端未返回 products 字段(请确认后端已重启到最新代码)'
  }
  if (Array.isArray(prods) && prods.length === 0) {
    return '本会话 AI 未推荐任何商品(检查 xhl_ai_chat_message.product_ids 是否记录了 SKU)'
  }
  return '暂无数据'
})

async function getList() {
  loading.value = true
  try {
    // 处理时间范围
    if (dateRange.value && dateRange.value.length === 2) {
      queryParams.beginTime = dateRange.value[0]
      queryParams.endTime = dateRange.value[1]
    } else {
      queryParams.beginTime = undefined
      queryParams.endTime = undefined
    }

    const res = await listSessions(queryParams)
    sessionList.value = res.data?.rows || []
    total.value = res.data?.total || 0
  } catch (e) {
    console.error('加载列表失败', e)
    ElMessage.error('加载列表失败: ' + (e.message || e))
  } finally {
    loading.value = false
  }
}

async function loadOverview() {
  try {
    const res = await getOverview()
    Object.assign(overview, res.data || {})
  } catch (e) {
    console.error('加载总览失败', e)
    ElMessage.error('加载总览失败: ' + (e.message || e))
  }
}

function handleQuery() {
  queryParams.pageNum = 1
  getList()
}

function resetQuery() {
  queryParams.userId = undefined
  queryParams.keyword = undefined
  dateRange.value = []
  queryParams.beginTime = undefined
  queryParams.endTime = undefined
  handleQuery()
}

function handleSelectionChange(selection) {
  selectedIds.value = selection.map(item => item.conversationId)
  multiple.value = selection.length === 0
}

async function handleView(row) {
  try {
    const res = await getSessionDetail(row.conversationId)
    if (res.data) {
      // 兜底: 旧版本后端可能不返回 products / tokenAggregate
      detail.value = {
        session: res.data.session || null,
        tokenAggregate: res.data.tokenAggregate || null,
        products: Array.isArray(res.data.products) ? res.data.products : [],
        messages: Array.isArray(res.data.messages) ? res.data.messages : [],
      }
      detailTitle.value = `会话详情 - ${row.title || row.conversationId.slice(0, 16)}`
      open.value = true
      if (detail.value.products.length === 0) {
        console.info('[chatLog] 本会话无商品推荐数据(products 字段为空) - 若后端已升级但仍空,确认 xhl_ai_chat_message.product_ids 是否记录了 SKU')
      }
    }
  } catch (e) {
    ElMessage.error('加载详情失败: ' + (e.message || e))
  }
}

function handleClose() {
  open.value = false
  detail.value = { session: null, tokenAggregate: null, products: [], messages: [] }
}

async function handleDeleteOne(row) {
  try {
    await ElMessageBox.confirm(`确认删除会话「${row.title || row.conversationId.slice(0, 16)}」?`, '提示', {
      type: 'warning'
    })
  } catch {
    return
  }
  await doDelete([row.conversationId])
}

async function handleDelete() {
  if (selectedIds.value.length === 0) return
  try {
    await ElMessageBox.confirm(`确认删除选中的 ${selectedIds.value.length} 个会话?`, '提示', {
      type: 'warning'
    })
  } catch {
    return
  }
  await doDelete(selectedIds.value)
}

async function doDelete(ids) {
  if (!ids || ids.length === 0) return
  try {
    if (ids.length === 1) {
      await delSession(ids[0])
    } else {
      // 批量走专用接口,一次事务完成
      const res = await delSessions(ids)
      // 即便后端返回的 deleted < ids.length,也提示用户
      const deleted = res?.data?.deleted ?? ids.length
      if (deleted < ids.length) {
        ElMessage.warning(`请求删除 ${ids.length} 个,实际成功 ${deleted} 个`)
      }
    }
  } catch (e) {
    ElMessage.error('删除失败: ' + (e.message || e))
    return
  }
  ElMessage.success(`成功删除 ${ids.length} 个会话`)
  getList()
  loadOverview()
}

onMounted(() => {
  getList()
  loadOverview()
})

onActivated(getList)
</script>

<style scoped>
.stat-card {
  text-align: center;
  padding: 8px 0;
}
.stat-label {
  font-size: 13px;
  color: #909399;
  margin-bottom: 8px;
}
.stat-value {
  font-size: 28px;
  font-weight: 600;
  color: #303133;
}
.detail-meta {
  padding: 0 20px 16px;
}
.token-aggregate { margin-top: 12px; }
.agg-card {
  background: #f5f7fa;
  border-radius: 6px;
  padding: 10px 12px;
  text-align: center;
}
.agg-label { font-size: 12px; color: #909399; }
.agg-value { font-size: 20px; font-weight: 600; color: #303133; margin: 4px 0 2px; }
.agg-sub { font-size: 11px; color: #909399; }
.cost-high { color: #f56c6c; font-weight: 600; }

.products-block { margin-top: 16px; }
.products-block h3 {
  margin: 0 0 10px;
  font-size: 14px;
  color: #303133;
}
.product-card {
  background: #fafbfc;
  border: 1px solid #ebeef5;
  border-radius: 6px;
  padding: 10px 12px;
  margin-bottom: 12px;
}
.product-name {
  font-size: 13px;
  font-weight: 500;
  color: #303133;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.product-meta {
  display: flex;
  justify-content: space-between;
  margin: 6px 0 4px;
  font-size: 12px;
}
.product-brand { color: #909399; }
.product-price { color: #f56c6c; font-weight: 600; }
.product-sku { font-size: 11px; color: #c0c4cc; font-family: Consolas, monospace; }
.products-empty { padding: 8px 0; }
.detail-messages {
  padding: 0 20px;
}
.detail-messages h3 {
  margin: 16px 0 12px;
  font-size: 15px;
  color: #303133;
}
.msg-bubble {
  margin-bottom: 12px;
  padding: 10px 14px;
  border-radius: 8px;
  background: #f5f7fa;
  max-width: 85%;
}
.msg-bubble.assistant {
  background: #ecf5ff;
  border: 1px solid #d9ecff;
  margin-left: auto;
}
.msg-bubble.user {
  background: #f0f9eb;
  border: 1px solid #e1f3d8;
}
.msg-role {
  font-size: 12px;
  color: #606266;
  margin-bottom: 4px;
  font-weight: 500;
}
.msg-content {
  font-size: 14px;
  color: #303133;
  line-height: 1.6;
  white-space: pre-wrap;
  word-break: break-word;
}
.msg-meta {
  font-size: 11px;
  color: #909399;
  margin-top: 4px;
}
.msg-time {
  font-size: 11px;
  color: #c0c4cc;
  margin-top: 4px;
  text-align: right;
}
</style>
