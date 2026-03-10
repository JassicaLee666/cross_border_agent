<!-- src/views/PredictionView.vue -->
<template>
  <div class="prediction-view">
    <div class="page-title"><el-icon><TrendCharts /></el-icon> 爆款预测</div>
    <el-row :gutter="16">
      <!-- Control -->
      <el-col :span="6">
        <div class="page-card">
          <div class="card-title">⚙️ 预测设置</div>
          <el-form label-position="top">
            <el-form-item label="预测模型">
              <el-radio-group v-model="forecastModel">
                <el-radio-button label="prophet">Prophet</el-radio-button>
                <el-radio-button label="arima">ARIMA</el-radio-button>
              </el-radio-group>
            </el-form-item>
            <el-form-item label="预测天数">
              <el-slider v-model="forecastDays" :min="7" :max="90" :step="7" show-stops show-input />
            </el-form-item>
            <el-button type="primary" :loading="loading" style="width:100%" @click="runDemoForecast">
              🚀 运行演示预测
            </el-button>
          </el-form>

          <template v-if="forecastResult">
            <el-divider />
            <el-descriptions :column="1" size="small">
              <el-descriptions-item label="预测模型">{{ forecastResult.model }}</el-descriptions-item>
              <el-descriptions-item label="模型精度">
                <el-tag type="success">{{ forecastResult.model_accuracy }}</el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="MAPE误差">{{ forecastResult.mape }}%</el-descriptions-item>
              <el-descriptions-item label="预测总量">{{ forecastResult.summary?.total_predicted_units }}</el-descriptions-item>
              <el-descriptions-item label="日均销量">{{ forecastResult.summary?.avg_daily_units }}</el-descriptions-item>
              <el-descriptions-item label="趋势方向">
                <el-tag :type="trendTagType(forecastResult.summary?.trend_direction)">
                  {{ trendLabel(forecastResult.summary?.trend_direction) }}
                </el-tag>
              </el-descriptions-item>
            </el-descriptions>
          </template>
        </div>
      </el-col>

      <!-- Chart -->
      <el-col :span="18">
        <div class="page-card">
          <div class="card-title">📈 销量预测图</div>
          <v-chart :option="forecastChartOption" style="height:420px" autoresize />
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { predictionAPI } from '@/api'

const loading = ref(false)
const forecastModel = ref('prophet')
const forecastDays = ref(30)
const forecastResult = ref(null)

async function runDemoForecast() {
  loading.value = true
  try {
    const res = await predictionAPI.demoForecast()
    forecastResult.value = res.data
  } finally {
    loading.value = false
  }
}

function trendTagType(t) { return t === 'rising' ? 'success' : t === 'declining' ? 'danger' : 'info' }
function trendLabel(t) { return t === 'rising' ? '📈 上升' : t === 'declining' ? '📉 下降' : '➡️ 平稳' }

const forecastChartOption = computed(() => {
  if (!forecastResult.value) return { title: { text: '暂无数据', left: 'center', top: 'middle' } }
  const preds = forecastResult.value.predictions || []
  const dates = preds.map((p) => p.date)
  const values = preds.map((p) => p.predicted_units)
  const lower = preds.map((p) => p.lower_bound)
  const upper = preds.map((p) => p.upper_bound)

  return {
    tooltip: { trigger: 'axis', axisPointer: { type: 'cross' } },
    legend: { data: ['预测销量', '置信区间上限', '置信区间下限'] },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: { type: 'category', data: dates, axisLabel: { rotate: 30, fontSize: 11 } },
    yAxis: { type: 'value', name: '销量（件）' },
    series: [
      {
        name: '预测销量',
        type: 'line',
        data: values,
        smooth: true,
        lineStyle: { color: '#667eea', width: 3 },
        itemStyle: { color: '#667eea' },
        areaStyle: { opacity: 0.1, color: '#667eea' },
        markLine: {
          data: [{ type: 'average', name: '均值' }],
          lineStyle: { color: '#ed8936', type: 'dashed' },
        },
      },
      {
        name: '置信区间上限',
        type: 'line',
        data: upper,
        smooth: true,
        lineStyle: { color: '#48bb78', width: 1, type: 'dashed' },
        itemStyle: { color: '#48bb78' },
      },
      {
        name: '置信区间下限',
        type: 'line',
        data: lower,
        smooth: true,
        lineStyle: { color: '#f56565', width: 1, type: 'dashed' },
        itemStyle: { color: '#f56565' },
      },
    ],
  }
})

// Auto-load on mount
runDemoForecast()
</script>

<style scoped lang="scss">
.card-title { font-size: 15px; font-weight: 600; margin-bottom: 12px; display: block; }
</style>
