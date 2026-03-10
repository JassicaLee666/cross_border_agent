<template>
  <div class="advertising-view">
    <div class="page-header">
      <h1>广告优化中心</h1>
      <p class="subtitle">智能广告策略分析与ROI提升</p>
    </div>

    <!-- 广告概览卡片 -->
    <div class="stats-grid">
      <div class="stat-card" v-for="stat in adStats" :key="stat.label">
        <div class="stat-icon" :style="{ background: stat.color }">
          <span>{{ stat.icon }}</span>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ stat.value }}</div>
          <div class="stat-label">{{ stat.label }}</div>
          <div class="stat-change" :class="stat.trend > 0 ? 'up' : 'down'">
            {{ stat.trend > 0 ? '▲' : '▼' }} {{ Math.abs(stat.trend) }}%
          </div>
        </div>
      </div>
    </div>

    <!-- 广告活动管理 -->
    <div class="section-card">
      <div class="section-header">
        <h2>广告活动管理</h2>
        <button class="btn-primary" @click="showCreateCampaign = true">
          + 创建活动
        </button>
      </div>

      <div class="filter-bar">
        <select v-model="filterStatus">
          <option value="">全部状态</option>
          <option value="active">运行中</option>
          <option value="paused">已暂停</option>
          <option value="ended">已结束</option>
        </select>
        <select v-model="filterType">
          <option value="">全部类型</option>
          <option value="sp">商品推广(SP)</option>
          <option value="sb">品牌推广(SB)</option>
          <option value="sd">展示推广(SD)</option>
        </select>
        <input v-model="searchKeyword" placeholder="搜索活动名称..." class="search-input" />
      </div>

      <table class="data-table">
        <thead>
          <tr>
            <th>活动名称</th>
            <th>类型</th>
            <th>状态</th>
            <th>日预算</th>
            <th>花费</th>
            <th>曝光量</th>
            <th>点击量</th>
            <th>CTR</th>
            <th>ACOS</th>
            <th>ROAS</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="campaign in filteredCampaigns" :key="campaign.id">
            <td>{{ campaign.name }}</td>
            <td><span class="badge" :class="campaign.type">{{ campaign.typeLabel }}</span></td>
            <td><span class="status-dot" :class="campaign.status"></span>{{ campaign.statusLabel }}</td>
            <td>¥{{ campaign.dailyBudget }}</td>
            <td>¥{{ campaign.spend }}</td>
            <td>{{ formatNumber(campaign.impressions) }}</td>
            <td>{{ formatNumber(campaign.clicks) }}</td>
            <td :class="getCTRClass(campaign.ctr)">{{ campaign.ctr }}%</td>
            <td :class="getACOSClass(campaign.acos)">{{ campaign.acos }}%</td>
            <td :class="getROASClass(campaign.roas)">{{ campaign.roas }}x</td>
            <td>
              <button class="btn-icon" @click="editCampaign(campaign)" title="编辑">✏️</button>
              <button class="btn-icon" @click="pauseCampaign(campaign)" title="暂停/启动">
                {{ campaign.status === 'active' ? '⏸️' : '▶️' }}
              </button>
              <button class="btn-icon" @click="viewDetails(campaign)" title="详情">📊</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- 关键词竞价优化 -->
    <div class="two-col">
      <div class="section-card">
        <h2>关键词竞价分析</h2>
        <div class="keyword-list">
          <div class="keyword-item" v-for="kw in topKeywords" :key="kw.word">
            <div class="kw-info">
              <span class="kw-word">{{ kw.word }}</span>
              <span class="kw-volume">搜索量: {{ kw.volume }}</span>
            </div>
            <div class="kw-metrics">
              <span class="bid-current">当前竞价: ¥{{ kw.currentBid }}</span>
              <span class="bid-suggest" :class="kw.suggestedBid > kw.currentBid ? 'increase' : 'decrease'">
                建议: ¥{{ kw.suggestedBid }}
              </span>
            </div>
            <div class="kw-performance">
              <div class="mini-bar" :style="{ width: kw.convRate + '%', background: '#4CAF50' }"></div>
              <span>转化率 {{ kw.convRate }}%</span>
            </div>
          </div>
        </div>
        <button class="btn-secondary full-width" @click="runBidOptimization">
          🤖 一键智能竞价优化
        </button>
      </div>

      <!-- AI 广告建议 -->
      <div class="section-card">
        <h2>🤖 AI 广告建议</h2>
        <div class="ai-suggestions">
          <div class="suggestion-item" v-for="suggestion in aiSuggestions" :key="suggestion.id">
            <div class="suggestion-header">
              <span class="priority-tag" :class="suggestion.priority">{{ suggestion.priority }}</span>
              <span class="suggestion-title">{{ suggestion.title }}</span>
            </div>
            <p class="suggestion-desc">{{ suggestion.description }}</p>
            <div class="suggestion-impact">
              预期收益: <strong>{{ suggestion.expectedImpact }}</strong>
            </div>
            <button class="btn-apply" @click="applySuggestion(suggestion)">
              应用建议
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- 广告效果趋势图 -->
    <div class="section-card">
      <h2>广告效果趋势 (近30天)</h2>
      <div class="chart-container">
        <div class="chart-placeholder">
          <div class="trend-bars">
            <div
              v-for="(bar, idx) in trendData"
              :key="idx"
              class="trend-bar-group"
            >
              <div class="bar spend-bar" :style="{ height: bar.spendPct + '%' }" title="花费"></div>
              <div class="bar revenue-bar" :style="{ height: bar.revenuePct + '%' }" title="销售额"></div>
            </div>
          </div>
          <div class="chart-legend">
            <span class="legend-item"><span class="dot spend"></span>广告花费</span>
            <span class="legend-item"><span class="dot revenue"></span>广告销售额</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

const filterStatus = ref('')
const filterType = ref('')
const searchKeyword = ref('')
const showCreateCampaign = ref(false)

const adStats = [
  { label: '总广告花费', value: '¥48,230', icon: '💰', color: 'linear-gradient(135deg,#667eea,#764ba2)', trend: 12 },
  { label: '广告销售额', value: '¥186,500', icon: '📈', color: 'linear-gradient(135deg,#11998e,#38ef7d)', trend: 18 },
  { label: '平均ACOS', value: '25.8%', icon: '🎯', color: 'linear-gradient(135deg,#f093fb,#f5576c)', trend: -3 },
  { label: '平均ROAS', value: '3.87x', icon: '🔄', color: 'linear-gradient(135deg,#4facfe,#00f2fe)', trend: 8 },
]

const campaigns = ref([
  { id: 1, name: 'Wireless Headphones - SP Main', type: 'sp', typeLabel: 'SP', status: 'active', statusLabel: '运行中', dailyBudget: 500, spend: 423, impressions: 125400, clicks: 2840, ctr: 2.26, acos: 22.3, roas: 4.48 },
  { id: 2, name: 'Brand Store - SB Campaign', type: 'sb', typeLabel: 'SB', status: 'active', statusLabel: '运行中', dailyBudget: 300, spend: 267, impressions: 89200, clicks: 1560, ctr: 1.75, acos: 31.2, roas: 3.21 },
  { id: 3, name: 'Retargeting - SD Display', type: 'sd', typeLabel: 'SD', status: 'paused', statusLabel: '已暂停', dailyBudget: 200, spend: 0, impressions: 0, clicks: 0, ctr: 0, acos: 0, roas: 0 },
  { id: 4, name: 'New Product Launch - SP', type: 'sp', typeLabel: 'SP', status: 'active', statusLabel: '运行中', dailyBudget: 800, spend: 645, impressions: 198700, clicks: 3920, ctr: 1.97, acos: 28.5, roas: 3.51 },
])

const topKeywords = ref([
  { word: 'wireless headphones', volume: 45000, currentBid: 1.2, suggestedBid: 1.5, convRate: 8.3 },
  { word: 'bluetooth earbuds', volume: 38000, currentBid: 0.9, suggestedBid: 0.8, convRate: 6.7 },
  { word: 'noise cancelling headphones', volume: 28000, currentBid: 1.8, suggestedBid: 2.1, convRate: 11.2 },
  { word: 'over ear headphones', volume: 22000, currentBid: 1.1, suggestedBid: 1.0, convRate: 5.4 },
  { word: 'gaming headset', volume: 19000, currentBid: 1.4, suggestedBid: 1.6, convRate: 9.1 },
])

const aiSuggestions = ref([
  { id: 1, priority: 'high', title: '提高高转化关键词竞价', description: '"noise cancelling headphones" 转化率高达11.2%，当前竞价偏低，建议提升至¥2.1以获取更多流量。', expectedImpact: '+¥12,400 月销售额' },
  { id: 2, priority: 'medium', title: '暂停低效关键词', description: '检测到8个关键词ACOS > 60%，建议暂停或降低竞价，可节省约¥3,200月预算。', expectedImpact: '-15% 无效花费' },
  { id: 3, priority: 'low', title: '扩展否定关键词', description: '发现"cheap"、"used"等低质量词汇带来无效点击，建议添加为否定关键词。', expectedImpact: '+2.1% CTR' },
])

const trendData = computed(() => {
  return Array.from({ length: 30 }, (_, i) => ({
    spendPct: 30 + Math.random() * 40,
    revenuePct: 50 + Math.random() * 40,
  }))
})

const filteredCampaigns = computed(() => {
  return campaigns.value.filter(c => {
    if (filterStatus.value && c.status !== filterStatus.value) return false
    if (filterType.value && c.type !== filterType.value) return false
    if (searchKeyword.value && !c.name.toLowerCase().includes(searchKeyword.value.toLowerCase())) return false
    return true
  })
})

const formatNumber = (n) => n >= 1000 ? (n / 1000).toFixed(1) + 'K' : n
const getCTRClass = (v) => v >= 2 ? 'good' : v >= 1 ? 'ok' : 'bad'
const getACOSClass = (v) => v <= 25 ? 'good' : v <= 35 ? 'ok' : 'bad'
const getROASClass = (v) => v >= 4 ? 'good' : v >= 3 ? 'ok' : 'bad'

const editCampaign = (c) => alert(`编辑活动: ${c.name}`)
const pauseCampaign = (c) => { c.status = c.status === 'active' ? 'paused' : 'active'; c.statusLabel = c.status === 'active' ? '运行中' : '已暂停' }
const viewDetails = (c) => alert(`查看详情: ${c.name}`)
const runBidOptimization = () => alert('正在运行AI竞价优化...')
const applySuggestion = (s) => alert(`正在应用建议: ${s.title}`)
</script>

<style scoped>
.advertising-view { padding: 24px; }
.page-header { margin-bottom: 24px; }
.page-header h1 { font-size: 24px; font-weight: 700; color: #1a1a2e; }
.subtitle { color: #666; margin-top: 4px; }
.stats-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin-bottom: 24px; }
.stat-card { display: flex; align-items: center; background: white; border-radius: 12px; padding: 20px; box-shadow: 0 2px 8px rgba(0,0,0,0.08); }
.stat-icon { width: 48px; height: 48px; border-radius: 12px; display: flex; align-items: center; justify-content: center; font-size: 20px; margin-right: 16px; flex-shrink: 0; }
.stat-value { font-size: 22px; font-weight: 700; }
.stat-label { font-size: 12px; color: #888; }
.stat-change.up { color: #4CAF50; font-size: 12px; }
.stat-change.down { color: #f44336; font-size: 12px; }
.section-card { background: white; border-radius: 12px; padding: 24px; margin-bottom: 24px; box-shadow: 0 2px 8px rgba(0,0,0,0.08); }
.section-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.section-header h2 { font-size: 18px; font-weight: 600; }
.btn-primary { background: #667eea; color: white; border: none; padding: 8px 16px; border-radius: 8px; cursor: pointer; font-size: 14px; }
.btn-secondary { background: #f5f5f5; color: #333; border: none; padding: 8px 16px; border-radius: 8px; cursor: pointer; }
.full-width { width: 100%; margin-top: 12px; }
.filter-bar { display: flex; gap: 12px; margin-bottom: 16px; }
.filter-bar select { padding: 8px 12px; border: 1px solid #e0e0e0; border-radius: 8px; font-size: 14px; }
.search-input { flex: 1; padding: 8px 12px; border: 1px solid #e0e0e0; border-radius: 8px; font-size: 14px; }
.data-table { width: 100%; border-collapse: collapse; font-size: 14px; }
.data-table th { background: #f8f9fa; padding: 10px 12px; text-align: left; border-bottom: 2px solid #e0e0e0; white-space: nowrap; }
.data-table td { padding: 10px 12px; border-bottom: 1px solid #f0f0f0; }
.badge { padding: 2px 8px; border-radius: 4px; font-size: 11px; font-weight: 600; }
.badge.sp { background: #e3f2fd; color: #1976d2; }
.badge.sb { background: #fff3e0; color: #e65100; }
.badge.sd { background: #f3e5f5; color: #7b1fa2; }
.status-dot { display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-right: 6px; }
.status-dot.active { background: #4CAF50; }
.status-dot.paused { background: #ff9800; }
.status-dot.ended { background: #9e9e9e; }
.good { color: #4CAF50; font-weight: 600; }
.ok { color: #ff9800; font-weight: 600; }
.bad { color: #f44336; font-weight: 600; }
.btn-icon { background: none; border: none; cursor: pointer; font-size: 16px; margin: 0 2px; }
.two-col { display: grid; grid-template-columns: 1fr 1fr; gap: 24px; }
.keyword-list { display: flex; flex-direction: column; gap: 12px; margin-bottom: 16px; }
.keyword-item { border: 1px solid #f0f0f0; border-radius: 8px; padding: 12px; }
.kw-info { display: flex; justify-content: space-between; margin-bottom: 6px; }
.kw-word { font-weight: 600; }
.kw-volume { font-size: 12px; color: #888; }
.kw-metrics { display: flex; gap: 16px; font-size: 13px; margin-bottom: 6px; }
.bid-suggest.increase { color: #4CAF50; }
.bid-suggest.decrease { color: #f44336; }
.kw-performance { display: flex; align-items: center; gap: 8px; font-size: 12px; }
.mini-bar { height: 4px; border-radius: 2px; min-width: 4px; }
.ai-suggestions { display: flex; flex-direction: column; gap: 12px; }
.suggestion-item { border: 1px solid #f0f0f0; border-radius: 8px; padding: 12px; }
.suggestion-header { display: flex; align-items: center; gap: 8px; margin-bottom: 6px; }
.priority-tag { padding: 2px 8px; border-radius: 4px; font-size: 11px; font-weight: 600; }
.priority-tag.high { background: #ffebee; color: #c62828; }
.priority-tag.medium { background: #fff3e0; color: #e65100; }
.priority-tag.low { background: #e8f5e9; color: #2e7d32; }
.suggestion-desc { font-size: 13px; color: #555; margin: 6px 0; }
.suggestion-impact { font-size: 12px; color: #888; margin-bottom: 8px; }
.btn-apply { background: #667eea; color: white; border: none; padding: 4px 12px; border-radius: 6px; cursor: pointer; font-size: 12px; }
.chart-container { height: 200px; }
.chart-placeholder { height: 100%; display: flex; flex-direction: column; }
.trend-bars { flex: 1; display: flex; align-items: flex-end; gap: 3px; padding: 0 4px; }
.trend-bar-group { flex: 1; display: flex; gap: 2px; align-items: flex-end; height: 100%; }
.bar { flex: 1; border-radius: 2px 2px 0 0; min-height: 4px; }
.spend-bar { background: #667eea; }
.revenue-bar { background: #4CAF50; }
.chart-legend { display: flex; gap: 16px; justify-content: center; padding-top: 8px; font-size: 12px; }
.legend-item { display: flex; align-items: center; gap: 4px; }
.dot { width: 10px; height: 10px; border-radius: 50%; display: inline-block; }
.dot.spend { background: #667eea; }
.dot.revenue { background: #4CAF50; }
</style>
