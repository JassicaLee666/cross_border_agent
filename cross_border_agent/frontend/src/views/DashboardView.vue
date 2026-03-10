<!-- src/views/DashboardView.vue -->
<template>
  <div class="dashboard">
    <div class="page-title">
      <el-icon><DataAnalysis /></el-icon>
      智能运营仪表盘
      <el-tag type="success" size="small" class="ml-2">实时</el-tag>
    </div>

    <!-- KPI Cards -->
    <el-row :gutter="16" class="kpi-row">
      <el-col :span="6" v-for="kpi in kpiCards" :key="kpi.key">
        <div class="kpi-card" :style="{ borderTop: `4px solid ${kpi.color}` }">
          <div class="kpi-icon" :style="{ background: kpi.color + '20' }">
            <el-icon :style="{ color: kpi.color }"><component :is="kpi.icon" /></el-icon>
          </div>
          <div class="kpi-content">
            <div class="kpi-value">{{ kpi.value }}</div>
            <div class="kpi-label">{{ kpi.label }}</div>
            <div class="kpi-change" :class="kpi.trend > 0 ? 'positive' : 'negative'">
              <el-icon><component :is="kpi.trend > 0 ? 'TrendCharts' : 'Bottom'" /></el-icon>
              {{ Math.abs(kpi.trend) }}%
            </div>
          </div>
        </div>
      </el-col>
    </el-row>

    <!-- Alert Bar -->
    <el-alert
      v-if="hasAlerts"
      type="warning"
      :closable="false"
      class="alert-bar"
      show-icon
    >
      <template #title>
        ⚠️ 有 {{ totalAlerts }} 项需要关注：
        {{ alertSummary }}
      </template>
    </el-alert>

    <!-- Charts Row -->
    <el-row :gutter="16" class="chart-row">
      <!-- Revenue Trend -->
      <el-col :span="16">
        <div class="page-card">
          <div class="card-header">
            <span class="card-title">📈 30日收入趋势</span>
            <el-radio-group v-model="revenueMetric" size="small">
              <el-radio-button label="revenue">收入</el-radio-button>
              <el-radio-button label="orders">订单</el-radio-button>
            </el-radio-group>
          </div>
          <v-chart :option="revenueChartOption" style="height: 300px" autoresize />
        </div>
      </el-col>

      <!-- Alerts Pie -->
      <el-col :span="8">
        <div class="page-card">
          <div class="card-header">
            <span class="card-title">🚨 预警分布</span>
          </div>
          <v-chart :option="alertPieOption" style="height: 300px" autoresize />
        </div>
      </el-col>
    </el-row>

    <!-- Top Products Table -->
    <div class="page-card">
      <div class="card-header">
        <span class="card-title">🏆 产品绩效排行</span>
        <el-button size="small" :icon="Refresh" @click="refreshData">刷新</el-button>
      </div>
      <el-table :data="topProducts" stripe style="width: 100%">
        <el-table-column type="index" label="排名" width="60" />
        <el-table-column prop="title" label="产品" min-width="200">
          <template #default="{ row }">
            <el-tooltip :content="row.title">
              <span class="product-title">{{ row.title }}</span>
            </el-tooltip>
          </template>
        </el-table-column>
        <el-table-column prop="revenue" label="月收入" width="120">
          <template #default="{ row }">
            <span class="revenue-text">${{ row.revenue?.toLocaleString() }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="orders" label="订单数" width="100" />
        <el-table-column prop="margin" label="利润率" width="100">
          <template #default="{ row }">
            <el-tag :type="row.margin >= 25 ? 'success' : row.margin >= 15 ? 'warning' : 'danger'" size="small">
              {{ row.margin }}%
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="trend" label="趋势" width="100">
          <template #default="{ row }">
            <el-tag :type="row.trend === 'rising' ? 'success' : row.trend === 'declining' ? 'danger' : 'info'" size="small">
              {{ row.trend === 'rising' ? '📈上升' : row.trend === 'declining' ? '📉下降' : '➡️平稳' }}
            </el-tag>
          </template>
        </el-table-column>
      </el-table>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useDashboardStore } from '@/stores/dashboard'
import { Refresh, DataAnalysis } from '@element-plus/icons-vue'
import { storeToRefs } from 'pinia'

const store = useDashboardStore()
const { kpis, alerts, topProducts, revenueTrend, loading } = storeToRefs(store)
const revenueMetric = ref('revenue')

const kpiCards = computed(() => [
  {
    key: 'revenue',
    label: '30日总收入',
    value: `$${((kpis.value.total_revenue_30d || 0) / 1000).toFixed(1)}K`,
    icon: 'Money',
    color: '#667eea',
    trend: 12.5,
  },
  {
    key: 'orders',
    label: '30日订单数',
    value: (kpis.value.total_orders_30d || 0).toLocaleString(),
    icon: 'ShoppingCart',
    color: '#48bb78',
    trend: 8.3,
  },
  {
    key: 'profit',
    label: '平均利润率',
    value: `${kpis.value.avg_profit_margin || 0}%`,
    icon: 'TrendCharts',
    color: '#ed8936',
    trend: 2.1,
  },
  {
    key: 'acos',
    label: '整体ACoS',
    value: `${kpis.value.overall_acos || 0}%`,
    icon: 'Promotion',
    color: '#f56565',
    trend: -3.2,
  },
])

const hasAlerts = computed(() => Object.values(alerts.value).some((v) => v > 0))
const totalAlerts = computed(() => Object.values(alerts.value).reduce((a, b) => a + b, 0))
const alertSummary = computed(() => {
  const parts = []
  if (alerts.value.low_stock) parts.push(`库存预警 ${alerts.value.low_stock} 个`)
  if (alerts.value.high_acos_campaigns) parts.push(`高ACoS广告 ${alerts.value.high_acos_campaigns} 个`)
  if (alerts.value.negative_reviews) parts.push(`差评 ${alerts.value.negative_reviews} 条`)
  return parts.join('，')
})

const revenueChartOption = computed(() => {
  const dates = revenueTrend.value.map((d) => d.date?.slice(5))
  const values = revenueTrend.value.map((d) => d[revenueMetric.value])
  return {
    tooltip: { trigger: 'axis' },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: { type: 'category', data: dates, boundaryGap: false, axisLabel: { fontSize: 11 } },
    yAxis: { type: 'value' },
    series: [{
      name: revenueMetric.value === 'revenue' ? '收入($)' : '订单数',
      type: 'line',
      data: values,
      smooth: true,
      areaStyle: { opacity: 0.15 },
      lineStyle: { color: '#667eea', width: 2 },
      itemStyle: { color: '#667eea' },
    }],
  }
})

const alertPieOption = computed(() => ({
  tooltip: { trigger: 'item' },
  legend: { orient: 'vertical', left: 'left', textStyle: { fontSize: 11 } },
  series: [{
    type: 'pie',
    radius: ['40%', '70%'],
    data: [
      { name: '库存预警', value: alerts.value.low_stock || 0, itemStyle: { color: '#f56565' } },
      { name: '差评', value: alerts.value.negative_reviews || 0, itemStyle: { color: '#ed8936' } },
      { name: '广告异常', value: alerts.value.high_acos_campaigns || 0, itemStyle: { color: '#ecc94b' } },
      { name: '滞销品', value: alerts.value.slow_movers || 0, itemStyle: { color: '#a0aec0' } },
    ],
  }],
}))

async function refreshData() {
  await store.fetchSummary()
}

let refreshInterval = null
onMounted(async () => {
  await store.fetchSummary()
  store.connectWebSocket()
  refreshInterval = setInterval(refreshData, 60000)
})

onUnmounted(() => {
  store.disconnectWebSocket()
  if (refreshInterval) clearInterval(refreshInterval)
})
</script>

<style lang="scss" scoped>
.kpi-row { margin-bottom: 16px; }

.kpi-card {
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  display: flex;
  align-items: center;
  gap: 16px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.06);
  transition: transform 0.2s, box-shadow 0.2s;
  &:hover { transform: translateY(-2px); box-shadow: 0 4px 12px rgba(0,0,0,0.1); }

  .kpi-icon {
    width: 48px; height: 48px; border-radius: 12px;
    display: flex; align-items: center; justify-content: center;
    .el-icon { font-size: 24px; }
  }
  .kpi-value { font-size: 24px; font-weight: 700; color: #1a202c; }
  .kpi-label { font-size: 13px; color: #718096; margin: 2px 0; }
  .kpi-change {
    font-size: 12px; display: flex; align-items: center; gap: 2px;
    &.positive { color: #48bb78; }
    &.negative { color: #f56565; }
  }
}

.alert-bar { margin-bottom: 16px; }
.chart-row { margin-bottom: 0; }

.card-header {
  display: flex; justify-content: space-between; align-items: center;
  margin-bottom: 16px;
  .card-title { font-size: 15px; font-weight: 600; }
}

.product-title {
  display: block; max-width: 200px;
  overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
}
.revenue-text { color: #48bb78; font-weight: 600; }
.ml-2 { margin-left: 8px; }
</style>
