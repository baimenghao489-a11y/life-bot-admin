<template>
  <div class="dashboard">
    <div class="dashboard-header">
      <h2>馨乐惠 AI 运营监控</h2>
      <div class="header-right">
        <el-select v-model="days" @change="onDaysChange" size="small" style="width: 120px">
          <el-option label="近 1 天" :value="1" />
          <el-option label="近 7 天" :value="7" />
          <el-option label="近 30 天" :value="30" />
          <el-option label="近 90 天" :value="90" />
        </el-select>
        <el-switch
          v-model="autoRefresh"
          active-text="自动刷新(30s)"
          size="small"
          @change="onAutoRefreshChange"
        />
        <el-button :icon="Refresh" @click="loadData" size="small" :loading="loading">立即刷新</el-button>
      </div>
    </div>

    <!-- 今日 4 卡 + 累计 2 卡 + 活跃 2 卡 -->
    <el-row :gutter="16" class="kpi-row">
      <el-col :span="6">
        <div class="kpi-card primary">
          <div class="kpi-label">今日对话</div>
          <div class="kpi-value">{{ data.today?.sessions || 0 }}</div>
          <div class="kpi-sub">会话数</div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="kpi-card success">
          <div class="kpi-label">今日消息</div>
          <div class="kpi-value">{{ data.today?.messages || 0 }}</div>
          <div class="kpi-sub">条</div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="kpi-card warning">
          <div class="kpi-label">今日 Token</div>
          <div class="kpi-value">{{ formatNum(data.today?.tokens) }}</div>
          <div class="kpi-sub">¥{{ data.today?.costCny?.toFixed(4) || '0.0000' }}</div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="kpi-card info">
          <div class="kpi-label">活跃用户（24h）</div>
          <div class="kpi-value">{{ data.active?.online24h || 0 }}</div>
          <div class="kpi-sub">1h 内 {{ data.active?.active1h || 0 }}</div>
        </div>
      </el-col>
    </el-row>

    <!-- 首次加载骨架占位,避免 0/N/A 闪烁 -->
    <el-skeleton v-if="!loaded" :rows="6" animated class="skeleton-block" />

    <el-row :gutter="16" class="kpi-row">
      <el-col :span="6">
        <div class="mini-card">
          <div class="mini-label">近 {{ days }} 天对话数</div>
          <div class="mini-value">{{ data.period?.sessions || 0 }}</div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="mini-card">
          <div class="mini-label">近 {{ days }} 天独立用户</div>
          <div class="mini-value">{{ data.period?.users || 0 }}</div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="mini-card">
          <div class="mini-label">近 {{ days }} 天 Token</div>
          <div class="mini-value">{{ formatNum(data.period?.tokens) }}</div>
          <div class="mini-sub">¥{{ data.period?.costCny?.toFixed(4) || '0.0000' }}</div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="mini-card">
          <div class="mini-label">最近 1h 在线</div>
          <div class="mini-value live">{{ data.active?.active1h || 0 }} <span class="live-dot">●</span></div>
        </div>
      </el-col>
    </el-row>

    <!-- 24h 消息趋势 + 长度分布 -->
    <el-row :gutter="16" class="mb8">
      <el-col :span="16">
        <el-card header="24 小时消息趋势">
          <div v-if="!data.hourlyTrend || data.hourlyTrend.length === 0" class="empty">暂无数据</div>
          <div v-else class="trend-chart">
            <div
              v-for="(item, i) in data.hourlyTrend"
              :key="i"
              class="trend-bar"
              :style="{ height: calcBarHeight(item.count) + 'px' }"
              :title="`${item.hour}: ${item.count} 条`"
            >
              <div class="trend-bar-value">{{ item.count }}</div>
              <div class="trend-bar-label">{{ item.hour.slice(11) }}</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card :header="`回复长度分布（近 ${days} 天）`">
          <div class="length-bucket" v-for="(v, k) in data.lengthBuckets" :key="k">
            <span class="length-label">{{ k }}</span>
            <div class="length-bar-wrap">
              <div class="length-bar" :style="{ width: calcLenPct(v) + '%' }"></div>
            </div>
            <span class="length-value">{{ v }}</span>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 实时活动 -->
    <el-card :header="`最近 10 条对话（近 ${days} 天内）`">
      <el-table :data="data.recentActivity || []" size="small" stripe>
        <el-table-column label="会话ID" prop="conversationId" width="180">
          <template #default="scope">
            <code class="mono">{{ scope.row.conversationId.slice(0, 16) }}…</code>
          </template>
        </el-table-column>
        <el-table-column label="用户" width="200">
          <template #default="scope">
            <span>{{ scope.row.userNickname || scope.row.userId }}</span>
          </template>
        </el-table-column>
        <el-table-column label="标题" prop="title" :show-overflow-tooltip="true" />
        <el-table-column label="消息数" prop="messageCount" width="80" align="center" />
        <el-table-column label="最后活跃" prop="lastMessageAt" width="170">
          <template #default="scope">
            <span :class="{ fresh: isFresh(scope.row.lastMessageAt) }">
              {{ relativeTime(scope.row.lastMessageAt) }}
            </span>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup name="XhlDashboard">
import { ref, reactive, onMounted, onUnmounted, onActivated, onDeactivated } from 'vue'
import { Refresh } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { getDashboardOverview } from '@/api/xhl/dashboard'

const data = reactive({})
const loading = ref(false)
const loaded = ref(false)
const autoRefresh = ref(true)
const days = ref(7)
let _timer = null

function startTimer() {
  if (_timer) return
  _timer = setInterval(loadData, 30_000)
}
function stopTimer() {
  if (_timer) {
    clearInterval(_timer)
    _timer = null
  }
}
function onAutoRefreshChange(v) {
  if (v) {
    startTimer()
    loadData()
  } else {
    stopTimer()
  }
}
function onDaysChange() {
  // 切换 days 后立刻拉一次,定时器下次 tick 也会用新值
  loadData()
}

function formatNum(n) {
  if (!n) return '0'
  if (n >= 10000) return (n / 10000).toFixed(1) + 'w'
  if (n >= 1000) return (n / 1000).toFixed(1) + 'k'
  return String(n)
}

function calcBarHeight(count) {
  const max = Math.max(...(data.hourlyTrend || []).map(d => d.count), 1)
  return Math.max(8, Math.round((count / max) * 180))
}

function calcLenPct(v) {
  const vals = Object.values(data.lengthBuckets || {})
  const max = Math.max(...vals, 1)
  return Math.round((v / max) * 100)
}

function isFresh(t) {
  if (!t) return false
  return (Date.now() - new Date(t).getTime()) < 60_000
}

function relativeTime(t) {
  if (!t) return '-'
  const diff = Date.now() - new Date(t).getTime()
  if (diff < 60_000) return '刚刚'
  if (diff < 3_600_000) return Math.floor(diff / 60_000) + ' 分钟前'
  if (diff < 86_400_000) return Math.floor(diff / 3_600_000) + ' 小时前'
  return Math.floor(diff / 86_400_000) + ' 天前'
}

async function loadData() {
  loading.value = true
  try {
    const res = await getDashboardOverview({ days: days.value })
    Object.assign(data, res.data || {})
    loaded.value = true
  } catch (e) {
    console.error('加载看板失败', e)
    ElMessage.error('加载看板失败: ' + (e.message || e))
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadData()
  if (autoRefresh.value) startTimer()
})

onActivated(() => {
  // 页面从 keepAlive 缓存恢复,重启定时器并立即拉一次
  if (autoRefresh.value) {
    startTimer()
    loadData()
  }
})

onDeactivated(stopTimer)
onUnmounted(stopTimer)
</script>

<style scoped>
.dashboard { padding: 0; }
.skeleton-block { margin-bottom: 16px; }
.dashboard-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16px;
}
.dashboard-header h2 { margin: 0; font-size: 20px; color: #303133; }
.header-right { display: flex; align-items: center; gap: 12px; }
.auto-refresh { color: #909399; font-size: 13px; }

.kpi-row { margin-bottom: 16px; }
.kpi-card {
  padding: 20px;
  border-radius: 8px;
  color: white;
  position: relative;
  overflow: hidden;
}
.kpi-card.primary { background: linear-gradient(135deg, #409EFF, #66b1ff); }
.kpi-card.success { background: linear-gradient(135deg, #67C23A, #85ce61); }
.kpi-card.warning { background: linear-gradient(135deg, #E6A23C, #ebb563); }
.kpi-card.info    { background: linear-gradient(135deg, #909399, #a6a9ad); }

.kpi-label { font-size: 13px; opacity: 0.9; }
.kpi-value { font-size: 36px; font-weight: 700; margin: 8px 0 4px; }
.kpi-sub  { font-size: 12px; opacity: 0.8; }

.mini-card {
  background: #f5f7fa;
  padding: 16px 20px;
  border-radius: 8px;
  text-align: center;
}
.mini-label { color: #909399; font-size: 13px; }
.mini-value { color: #303133; font-size: 28px; font-weight: 700; margin-top: 4px; }
.mini-value.live { color: #f56c6c; }
.mini-sub { color: #909399; font-size: 12px; margin-top: 2px; }
.live-dot { color: #f56c6c; animation: blink 1s infinite; }
@keyframes blink { 0%,100%{ opacity:1 } 50%{ opacity:0.3 } }

.mb8 { margin-bottom: 16px; }

.trend-chart {
  display: flex;
  align-items: flex-end;
  gap: 4px;
  height: 200px;
  padding: 0 8px;
  overflow-x: auto;
}
.trend-bar {
  flex: 0 0 36px;
  background: linear-gradient(180deg, #409EFF, #66b1ff);
  border-radius: 4px 4px 0 0;
  display: flex;
  flex-direction: column;
  justify-content: flex-end;
  align-items: center;
  position: relative;
  transition: height 0.5s;
  cursor: pointer;
}
.trend-bar-value { color: white; font-size: 11px; padding: 2px 0; font-weight: 600; }
.trend-bar-label { color: #909399; font-size: 10px; transform: rotate(-45deg); white-space: nowrap; margin-top: 4px; }

.length-bucket { display: flex; align-items: center; gap: 8px; padding: 8px 0; }
.length-label { width: 70px; font-size: 13px; color: #606266; }
.length-bar-wrap { flex: 1; background: #f5f7fa; height: 16px; border-radius: 8px; overflow: hidden; }
.length-bar { background: #67C23A; height: 100%; transition: width 0.5s; }
.length-value { width: 50px; text-align: right; font-weight: 600; color: #303133; }

.empty { text-align: center; color: #909399; padding: 60px 0; }

.mono { font-family: 'Consolas', 'Monaco', monospace; font-size: 12px; }
.fresh { color: #67C23A; font-weight: 600; }
</style>
