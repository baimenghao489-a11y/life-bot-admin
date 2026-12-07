<template>
  <div class="app-container">
    <!-- 时间范围 / 用户筛选 -->
    <el-form :inline="true" class="mb8">
      <el-form-item label="统计范围">
        <el-select v-model="days" @change="loadData" style="width: 140px">
          <el-option label="近 7 天" :value="7" />
          <el-option label="近 30 天" :value="30" />
          <el-option label="近 90 天" :value="90" />
        </el-select>
      </el-form-item>
      <el-form-item label="用户ID">
        <el-input
          v-model="userId"
          placeholder="mock_xxx / wx_xxx"
          clearable
          style="width: 200px"
          @keyup.enter="loadData"
          @clear="loadData"
        />
      </el-form-item>
      <el-form-item>
        <el-button type="primary" icon="Search" @click="loadData">查询</el-button>
        <el-button icon="Refresh" @click="resetFilter">重置</el-button>
      </el-form-item>
      <el-form-item v-if="userId">
        <el-tag type="info" closable @close="resetFilter">
          当前筛选: {{ userId }}<span v-if="userNickname">（{{ userNickname }}）</span>
        </el-tag>
      </el-form-item>
    </el-form>

    <!-- 首次加载占位 -->
    <el-skeleton v-if="!loaded" :rows="6" animated class="skeleton-block" />

    <!-- 核心 KPI 6 卡:Token / 费用 / 调用 / 活跃 / 失败率 / 平均耗时 -->
    <el-row :gutter="16" class="mb8" v-if="loaded">
      <el-col :span="8">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-label">总 Token</div>
            <div class="stat-value">{{ formatNum(overview.totalTokens) }}</div>
            <div class="stat-sub">今日 {{ formatNum(overview.todayTokens) }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-label">总费用 (元)</div>
            <div class="stat-value">¥ {{ overview.totalCostCny?.toFixed(4) || '0.0000' }}</div>
            <div class="stat-sub">今日 ¥{{ overview.todayCostCny?.toFixed(4) || '0.0000' }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-label">总调用次数</div>
            <div class="stat-value">{{ formatNum(overview.totalCalls) }}</div>
            <div class="stat-sub">今日 {{ overview.todayCalls || 0 }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-label">活跃用户</div>
            <div class="stat-value">{{ overview.activeUsers || 0 }}</div>
            <div class="stat-sub">近 {{ days }} 天</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-label">失败率</div>
            <div class="stat-value" :class="failureRateClass(overview.totalFailureRate)">
              {{ ((overview.totalFailureRate || 0) * 100).toFixed(2) }}%
            </div>
            <div class="stat-sub">失败 {{ overview.totalFailedCount || 0 }} 次</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-label">平均响应耗时</div>
            <div class="stat-value">{{ formatDuration(overview.avgDurationMs) }}</div>
            <div class="stat-sub">全量平均</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 趋势:ECharts 折线 + 折叠表格 -->
    <el-card class="mb8">
      <template #header>
        <div class="card-header">
          <span>每日 Token 用量趋势</span>
          <el-radio-group v-model="trendView" size="small">
            <el-radio-button label="chart">折线图</el-radio-button>
            <el-radio-button label="table">数据表</el-radio-button>
          </el-radio-group>
        </div>
      </template>

      <div v-if="!overview.dailyTrend || overview.dailyTrend.length === 0" class="empty-tip">
        暂无数据,发起几次对话后会显示
      </div>

      <div v-else-if="trendView === 'chart'" ref="trendChartEl" class="trend-chart"></div>

      <el-table v-else :data="overview.dailyTrend" stripe size="small">
        <el-table-column label="日期" prop="date" width="110" />
        <el-table-column label="调用" prop="callCount" width="70" align="center" />
        <el-table-column label="失败" prop="failedCount" width="60" align="center">
          <template #default="scope">
            <span :class="scope.row.failedCount > 0 ? 'text-danger' : ''">{{ scope.row.failedCount }}</span>
          </template>
        </el-table-column>
        <el-table-column label="失败率" width="80" align="right">
          <template #default="scope">
            <span :class="failureRateClass(scope.row.failureRate)">
              {{ (scope.row.failureRate * 100).toFixed(2) }}%
            </span>
          </template>
        </el-table-column>
        <el-table-column label="平均耗时" width="90" align="right">
          <template #default="scope">{{ formatDuration(scope.row.avgDurationMs) }}</template>
        </el-table-column>
        <el-table-column label="输入 Token" prop="promptTokens" align="right">
          <template #default="scope">{{ formatNum(scope.row.promptTokens) }}</template>
        </el-table-column>
        <el-table-column label="输出 Token" prop="completionTokens" align="right">
          <template #default="scope">{{ formatNum(scope.row.completionTokens) }}</template>
        </el-table-column>
        <el-table-column label="总 Token" prop="totalTokens" align="right">
          <template #default="scope">
            <strong>{{ formatNum(scope.row.totalTokens) }}</strong>
          </template>
        </el-table-column>
        <el-table-column label="费用 (元)" prop="costCny" align="right">
          <template #default="scope">¥ {{ scope.row.costCny?.toFixed(4) || '0.0000' }}</template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 双栏:按模型 + TOP 用户 -->
    <el-row :gutter="16">
      <el-col :span="12">
        <el-card header="按模型聚合">
          <el-table :data="overview.byModel || []" size="small">
            <el-table-column label="模型" prop="modelCode" />
            <el-table-column label="调用" prop="callCount" width="80" align="center" />
            <el-table-column label="Token" prop="totalTokens" align="right">
              <template #default="scope">{{ formatNum(scope.row.totalTokens) }}</template>
            </el-table-column>
            <el-table-column label="费用" prop="costCny" align="right">
              <template #default="scope">¥ {{ scope.row.costCny?.toFixed(4) }}</template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card header="TOP 10 用户(按 Token 消耗)">
          <el-table :data="overview.topUsers || []" size="small">
            <el-table-column label="用户ID" prop="userId" :show-overflow-tooltip="true" />
            <el-table-column label="昵称" prop="userNickname" width="100" :show-overflow-tooltip="true" />
            <el-table-column label="调用" prop="callCount" width="60" align="center" />
            <el-table-column label="Token" prop="totalTokens" align="right">
              <template #default="scope">{{ formatNum(scope.row.totalTokens) }}</template>
            </el-table-column>
            <el-table-column label="费用" prop="costCny" align="right">
              <template #default="scope">¥ {{ scope.row.costCny?.toFixed(4) }}</template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup name="XhlAiTokenUsage">
import { ref, reactive, onMounted, onUnmounted, nextTick, watch } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import * as echarts from 'echarts'
import { getTokenOverview } from '@/api/xhl/tokenUsage'

const route = useRoute()
const days = ref(30)
const userId = ref('')
const userNickname = ref('')
const overview = reactive({})
const loading = ref(false)
const loaded = ref(false)
const trendView = ref('chart')
const trendChartEl = ref(null)
let trendChart = null

function resetFilter() {
  userId.value = ''
  userNickname.value = ''
  loadData()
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

function failureRateClass(rate) {
  if (rate >= 0.1) return 'text-danger'
  if (rate >= 0.05) return 'text-warning'
  return 'text-success'
}

function buildChartOption() {
  const trend = overview.dailyTrend || []
  const dates = trend.map(d => d.date)
  return {
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'cross' },
    },
    legend: { data: ['总 Token', '调用次数', '失败率(%)', '平均耗时(s)'], top: 0 },
    grid: { left: 50, right: 60, bottom: 40, top: 40, containLabel: true },
    xAxis: { type: 'category', data: dates, boundaryGap: false },
    yAxis: [
      { type: 'value', name: 'Token / 次', position: 'left' },
      { type: 'value', name: '% / s', position: 'right', axisLabel: { formatter: '{value}' } },
    ],
    series: [
      {
        name: '总 Token', type: 'line', smooth: true, yAxisIndex: 0,
        data: trend.map(d => d.totalTokens),
        itemStyle: { color: '#409EFF' }, areaStyle: { opacity: 0.15 },
      },
      {
        name: '调用次数', type: 'line', smooth: true, yAxisIndex: 0,
        data: trend.map(d => d.callCount),
        itemStyle: { color: '#67C23A' },
      },
      {
        name: '失败率(%)', type: 'line', smooth: true, yAxisIndex: 1,
        data: trend.map(d => +(d.failureRate * 100).toFixed(2)),
        itemStyle: { color: '#F56C6C' },
      },
      {
        name: '平均耗时(s)', type: 'line', smooth: true, yAxisIndex: 1,
        data: trend.map(d => +(d.avgDurationMs / 1000).toFixed(2)),
        itemStyle: { color: '#E6A23C' },
      },
    ],
  }
}

function renderChart() {
  if (!trendChartEl.value || trendView.value !== 'chart') return
  if (!trendChart) {
    trendChart = echarts.init(trendChartEl.value, 'macarons')
  }
  trendChart.setOption(buildChartOption(), true)
}

function disposeChart() {
  if (trendChart) {
    trendChart.dispose()
    trendChart = null
  }
}

async function loadData() {
  loading.value = true
  try {
    const res = await getTokenOverview({
      days: days.value,
      userId: userId.value || undefined,
    })
    Object.assign(overview, res.data || {})
    loaded.value = true
    await nextTick()
    renderChart()
  } catch (e) {
    console.error('加载 Token 总览失败', e)
    ElMessage.error('加载 Token 总览失败: ' + (e.message || e))
  } finally {
    loading.value = false
  }
}

watch(trendView, async () => {
  await nextTick()
  if (trendView.value === 'chart') {
    renderChart()
  } else {
    disposeChart()
  }
})

onMounted(() => {
  if (route.query.userId) {
    userId.value = String(route.query.userId)
    userNickname.value = String(route.query.userNickname || '')
  }
  loadData()
  window.addEventListener('resize', handleResize)
})

function handleResize() {
  trendChart && trendChart.resize()
}

onUnmounted(() => {
  disposeChart()
  window.removeEventListener('resize', handleResize)
})
</script>

<style scoped>
.skeleton-block { margin-bottom: 16px; }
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
.stat-sub {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
}
.text-danger  { color: #f56c6c; }
.text-warning { color: #e6a23c; }
.text-success { color: #67c23a; }

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.trend-chart {
  height: 360px;
  width: 100%;
}

.empty-tip {
  text-align: center;
  color: #909399;
  padding: 32px 0;
  font-size: 14px;
}
</style>
