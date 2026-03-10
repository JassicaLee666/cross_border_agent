<template>
  <div class="inventory-view">
    <div class="page-header">
      <h1>库存与供应链管理</h1>
      <p class="subtitle">实时库存监控 · 智能补货预测 · 供应商管理</p>
    </div>

    <!-- 库存预警栏 -->
    <div class="alert-bar" v-if="alerts.length">
      <div class="alert-item" v-for="a in alerts" :key="a.id" :class="a.level">
        <span class="alert-icon">{{ a.icon }}</span>
        <span>{{ a.message }}</span>
        <button class="btn-dismiss" @click="dismissAlert(a.id)">×</button>
      </div>
    </div>

    <!-- 库存概览 -->
    <div class="stats-grid">
      <div class="stat-card" v-for="s in inventoryStats" :key="s.label">
        <div class="stat-icon" :style="{ background: s.color }">{{ s.icon }}</div>
        <div class="stat-info">
          <div class="stat-value">{{ s.value }}</div>
          <div class="stat-label">{{ s.label }}</div>
        </div>
      </div>
    </div>

    <!-- SKU 库存列表 -->
    <div class="section-card">
      <div class="section-header">
        <h2>SKU 库存状态</h2>
        <div class="header-actions">
          <button class="btn-secondary" @click="exportInventory">📥 导出报表</button>
          <button class="btn-primary" @click="runReplenishPlan">🤖 生成补货计划</button>
        </div>
      </div>

      <div class="filter-bar">
        <select v-model="filterWarehouse">
          <option value="">全部仓库</option>
          <option value="FBA_US">FBA-美国</option>
          <option value="FBA_EU">FBA-欧洲</option>
          <option value="LOCAL">本地仓</option>
        </select>
        <select v-model="filterStatus">
          <option value="">全部状态</option>
          <option value="normal">正常</option>
          <option value="low">偏低</option>
          <option value="critical">紧急</option>
          <option value="overstock">积压</option>
        </select>
        <input v-model="searchSKU" placeholder="搜索 SKU / 品名..." class="search-input" />
      </div>

      <table class="data-table">
        <thead>
          <tr>
            <th>SKU</th>
            <th>产品名称</th>
            <th>仓库</th>
            <th>可售库存</th>
            <th>在途库存</th>
            <th>日均销量</th>
            <th>可售天数</th>
            <th>补货建议量</th>
            <th>状态</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="sku in filteredSKUs" :key="sku.id">
            <td class="sku-code">{{ sku.sku }}</td>
            <td>{{ sku.name }}</td>
            <td>{{ sku.warehouse }}</td>
            <td>{{ sku.available }}</td>
            <td>{{ sku.inTransit }}</td>
            <td>{{ sku.dailySales }}</td>
            <td>
              <span class="days-badge" :class="getDaysClass(sku.daysLeft)">{{ sku.daysLeft }}天</span>
            </td>
            <td class="replenish">{{ sku.replenishQty > 0 ? sku.replenishQty : '-' }}</td>
            <td><span class="status-badge" :class="sku.status">{{ sku.statusLabel }}</span></td>
            <td>
              <button class="btn-icon" @click="createOrder(sku)" title="创建补货单">📦</button>
              <button class="btn-icon" @click="viewHistory(sku)" title="查看历史">📊</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- 供应商管理 -->
    <div class="two-col">
      <div class="section-card">
        <h2>供应商评估</h2>
        <div class="supplier-list">
          <div class="supplier-item" v-for="sup in suppliers" :key="sup.id">
            <div class="supplier-header">
              <span class="supplier-name">{{ sup.name }}</span>
              <span class="supplier-score" :class="getScoreClass(sup.score)">{{ sup.score }}分</span>
            </div>
            <div class="supplier-metrics">
              <div class="metric-row">
                <span>准时交货率</span>
                <div class="progress-bar">
                  <div class="progress-fill" :style="{ width: sup.onTime + '%', background: '#4CAF50' }"></div>
                </div>
                <span>{{ sup.onTime }}%</span>
              </div>
              <div class="metric-row">
                <span>质量合格率</span>
                <div class="progress-bar">
                  <div class="progress-fill" :style="{ width: sup.quality + '%', background: '#2196F3' }"></div>
                </div>
                <span>{{ sup.quality }}%</span>
              </div>
              <div class="metric-row">
                <span>价格竞争力</span>
                <div class="progress-bar">
                  <div class="progress-fill" :style="{ width: sup.price + '%', background: '#FF9800' }"></div>
                </div>
                <span>{{ sup.price }}%</span>
              </div>
            </div>
            <div class="supplier-footer">
              <span>交货周期: {{ sup.leadTime }}天</span>
              <span>MOQ: {{ sup.moq }}件</span>
              <button class="btn-contact" @click="contactSupplier(sup)">联系</button>
            </div>
          </div>
        </div>
      </div>

      <!-- 补货预测图 -->
      <div class="section-card">
        <h2>库存消耗预测 (未来60天)</h2>
        <div class="forecast-chart">
          <div class="forecast-lines">
            <div class="forecast-line" v-for="(pt, idx) in forecastPoints" :key="idx"
              :style="{ left: (idx / (forecastPoints.length - 1)) * 100 + '%', bottom: pt.pct + '%' }"
              :class="{ critical: pt.value < 100 }"
            ></div>
          </div>
          <div class="forecast-area" :style="clipPath"></div>
          <div class="safety-line" :style="{ bottom: safetyPct + '%' }">
            <span class="safety-label">安全库存线</span>
          </div>
        </div>
        <div class="forecast-info">
          <p>📅 预计 <strong>{{ daysToStockout }}</strong> 天后触及安全库存线</p>
          <p>📦 建议在 <strong>{{ replenishDate }}</strong> 前发出补货</p>
        </div>
      </div>
    </div>

    <!-- 物流追踪 -->
    <div class="section-card">
      <h2>在途订单追踪</h2>
      <div class="shipment-list">
        <div class="shipment-item" v-for="ship in shipments" :key="ship.id">
          <div class="shipment-id">{{ ship.id }}</div>
          <div class="shipment-route">{{ ship.origin }} → {{ ship.destination }}</div>
          <div class="shipment-progress">
            <div class="step" v-for="(step, si) in ship.steps" :key="si" :class="{ done: step.done, current: step.current }">
              <div class="step-dot"></div>
              <div class="step-label">{{ step.label }}</div>
            </div>
          </div>
          <div class="shipment-eta">预计到达: {{ ship.eta }}</div>
          <div class="shipment-qty">数量: {{ ship.qty }}件</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

const filterWarehouse = ref('')
const filterStatus = ref('')
const searchSKU = ref('')

const alerts = ref([
  { id: 1, level: 'critical', icon: '🚨', message: 'SKU-WH-001 库存不足15天，请立即补货！' },
  { id: 2, level: 'warning', icon: '⚠️', message: 'SKU-BT-003 在途货物延误，预计延迟7天到达' },
])

const inventoryStats = [
  { label: '在售SKU总数', value: '234', icon: '📦', color: 'linear-gradient(135deg,#667eea,#764ba2)' },
  { label: '仓储总货值', value: '¥1,284,500', icon: '💰', color: 'linear-gradient(135deg,#11998e,#38ef7d)' },
  { label: '待补货SKU', value: '18', icon: '⚠️', color: 'linear-gradient(135deg,#f093fb,#f5576c)' },
  { label: '在途货物', value: '42单', icon: '🚢', color: 'linear-gradient(135deg,#4facfe,#00f2fe)' },
]

const skuList = ref([
  { id: 1, sku: 'WH-BT-001', name: 'Wireless Headphones Pro', warehouse: 'FBA_US', available: 245, inTransit: 500, dailySales: 22, daysLeft: 11, replenishQty: 800, status: 'critical', statusLabel: '紧急' },
  { id: 2, sku: 'WH-BT-002', name: 'Bluetooth Earbuds Lite', warehouse: 'FBA_US', available: 680, inTransit: 0, dailySales: 18, daysLeft: 38, replenishQty: 360, status: 'low', statusLabel: '偏低' },
  { id: 3, sku: 'WH-EU-001', name: 'Wireless Headphones Pro EU', warehouse: 'FBA_EU', available: 1240, inTransit: 600, dailySales: 15, daysLeft: 83, replenishQty: 0, status: 'normal', statusLabel: '正常' },
  { id: 4, sku: 'WH-NC-003', name: 'Noise Cancelling Headset', warehouse: 'FBA_US', available: 2850, inTransit: 0, dailySales: 8, daysLeft: 356, replenishQty: 0, status: 'overstock', statusLabel: '积压' },
  { id: 5, sku: 'WH-GH-004', name: 'Gaming Headset RGB', warehouse: 'LOCAL', available: 430, inTransit: 200, dailySales: 12, daysLeft: 36, replenishQty: 240, status: 'low', statusLabel: '偏低' },
])

const suppliers = ref([
  { id: 1, name: '深圳华耳电子有限公司', score: 92, onTime: 96, quality: 98, price: 85, leadTime: 25, moq: 500 },
  { id: 2, name: '广州声科制造厂', score: 78, onTime: 82, quality: 91, price: 92, leadTime: 30, moq: 300 },
  { id: 3, name: '东莞精品耳机工厂', score: 85, onTime: 88, quality: 95, price: 78, leadTime: 20, moq: 1000 },
])

const shipments = ref([
  {
    id: 'SHP-2024-0891', origin: '深圳', destination: 'FBA-美国', eta: '2024-12-28', qty: 800,
    steps: [
      { label: '生产完成', done: true, current: false },
      { label: '已发货', done: true, current: false },
      { label: '清关中', done: false, current: true },
      { label: '已入库', done: false, current: false },
    ]
  },
  {
    id: 'SHP-2024-0892', origin: '广州', destination: 'FBA-欧洲', eta: '2025-01-05', qty: 600,
    steps: [
      { label: '生产完成', done: true, current: false },
      { label: '已发货', done: false, current: true },
      { label: '清关中', done: false, current: false },
      { label: '已入库', done: false, current: false },
    ]
  },
])

const forecastPoints = computed(() =>
  Array.from({ length: 20 }, (_, i) => ({ value: Math.max(0, 1000 - i * 55 + (Math.random() - 0.5) * 60), pct: Math.max(2, 90 - i * 4.3) }))
)
const safetyPct = 15
const daysToStockout = 38
const replenishDate = '2025-01-10'
const clipPath = computed(() => 'background: linear-gradient(180deg,rgba(102,126,234,0.3) 0%,rgba(102,126,234,0.05) 100%)')

const filteredSKUs = computed(() =>
  skuList.value.filter(s => {
    if (filterWarehouse.value && s.warehouse !== filterWarehouse.value) return false
    if (filterStatus.value && s.status !== filterStatus.value) return false
    if (searchSKU.value && !s.sku.toLowerCase().includes(searchSKU.value.toLowerCase()) && !s.name.toLowerCase().includes(searchSKU.value.toLowerCase())) return false
    return true
  })
)

const dismissAlert = (id) => { alerts.value = alerts.value.filter(a => a.id !== id) }
const getDaysClass = (d) => d < 15 ? 'critical' : d < 30 ? 'warning' : 'ok'
const getScoreClass = (s) => s >= 90 ? 'excellent' : s >= 80 ? 'good' : 'average'
const createOrder = (sku) => alert(`创建补货单: ${sku.sku}，建议补货 ${sku.replenishQty} 件`)
const viewHistory = (sku) => alert(`查看 ${sku.sku} 销售历史`)
const exportInventory = () => alert('正在导出库存报表...')
const runReplenishPlan = () => alert('AI 正在生成智能补货计划...')
const contactSupplier = (sup) => alert(`联系供应商: ${sup.name}`)
</script>

<style scoped>
.inventory-view { padding: 24px; }
.page-header { margin-bottom: 16px; }
.page-header h1 { font-size: 24px; font-weight: 700; color: #1a1a2e; }
.subtitle { color: #666; margin-top: 4px; font-size: 14px; }
.alert-bar { display: flex; flex-direction: column; gap: 8px; margin-bottom: 16px; }
.alert-item { display: flex; align-items: center; gap: 10px; padding: 10px 16px; border-radius: 8px; font-size: 14px; }
.alert-item.critical { background: #ffebee; border-left: 4px solid #f44336; color: #c62828; }
.alert-item.warning { background: #fff8e1; border-left: 4px solid #ff9800; color: #e65100; }
.btn-dismiss { margin-left: auto; background: none; border: none; font-size: 18px; cursor: pointer; color: #888; }
.stats-grid { display: grid; grid-template-columns: repeat(4,1fr); gap: 16px; margin-bottom: 24px; }
.stat-card { display: flex; align-items: center; background: white; border-radius: 12px; padding: 20px; box-shadow: 0 2px 8px rgba(0,0,0,0.08); }
.stat-icon { width: 48px; height: 48px; border-radius: 12px; display: flex; align-items: center; justify-content: center; font-size: 20px; margin-right: 16px; flex-shrink: 0; }
.stat-value { font-size: 22px; font-weight: 700; }
.stat-label { font-size: 12px; color: #888; }
.section-card { background: white; border-radius: 12px; padding: 24px; margin-bottom: 24px; box-shadow: 0 2px 8px rgba(0,0,0,0.08); }
.section-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.section-header h2 { font-size: 18px; font-weight: 600; }
.header-actions { display: flex; gap: 8px; }
.btn-primary { background: #667eea; color: white; border: none; padding: 8px 16px; border-radius: 8px; cursor: pointer; font-size: 14px; }
.btn-secondary { background: #f5f5f5; color: #333; border: none; padding: 8px 16px; border-radius: 8px; cursor: pointer; }
.filter-bar { display: flex; gap: 12px; margin-bottom: 16px; }
.filter-bar select { padding: 8px 12px; border: 1px solid #e0e0e0; border-radius: 8px; font-size: 14px; }
.search-input { flex: 1; padding: 8px 12px; border: 1px solid #e0e0e0; border-radius: 8px; font-size: 14px; }
.data-table { width: 100%; border-collapse: collapse; font-size: 14px; }
.data-table th { background: #f8f9fa; padding: 10px 12px; text-align: left; border-bottom: 2px solid #e0e0e0; white-space: nowrap; }
.data-table td { padding: 10px 12px; border-bottom: 1px solid #f0f0f0; }
.sku-code { font-family: monospace; font-weight: 600; color: #667eea; }
.days-badge { padding: 2px 8px; border-radius: 12px; font-size: 12px; font-weight: 600; }
.days-badge.critical { background: #ffebee; color: #c62828; }
.days-badge.warning { background: #fff3e0; color: #e65100; }
.days-badge.ok { background: #e8f5e9; color: #2e7d32; }
.replenish { font-weight: 600; color: #f44336; }
.status-badge { padding: 2px 8px; border-radius: 12px; font-size: 12px; }
.status-badge.critical { background: #ffebee; color: #c62828; }
.status-badge.low { background: #fff3e0; color: #e65100; }
.status-badge.normal { background: #e8f5e9; color: #2e7d32; }
.status-badge.overstock { background: #e3f2fd; color: #1565c0; }
.btn-icon { background: none; border: none; cursor: pointer; font-size: 16px; margin: 0 2px; }
.two-col { display: grid; grid-template-columns: 1fr 1fr; gap: 24px; }
.supplier-list { display: flex; flex-direction: column; gap: 16px; }
.supplier-item { border: 1px solid #f0f0f0; border-radius: 10px; padding: 16px; }
.supplier-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; }
.supplier-name { font-weight: 600; font-size: 15px; }
.supplier-score { font-size: 18px; font-weight: 700; }
.supplier-score.excellent { color: #2e7d32; }
.supplier-score.good { color: #1565c0; }
.supplier-score.average { color: #e65100; }
.metric-row { display: flex; align-items: center; gap: 8px; margin-bottom: 6px; font-size: 13px; }
.metric-row span:first-child { width: 80px; color: #666; }
.progress-bar { flex: 1; height: 6px; background: #f0f0f0; border-radius: 3px; overflow: hidden; }
.progress-fill { height: 100%; border-radius: 3px; transition: width 0.3s; }
.supplier-footer { display: flex; align-items: center; gap: 16px; font-size: 13px; color: #888; margin-top: 10px; }
.btn-contact { margin-left: auto; background: #667eea; color: white; border: none; padding: 4px 12px; border-radius: 6px; cursor: pointer; font-size: 12px; }
.forecast-chart { height: 150px; background: #f8f9fa; border-radius: 8px; position: relative; overflow: hidden; margin-bottom: 12px; }
.safety-line { position: absolute; left: 0; right: 0; height: 2px; background: #f44336; border-top: 2px dashed #f44336; }
.safety-label { position: absolute; right: 8px; top: -18px; font-size: 11px; color: #f44336; }
.forecast-info p { margin: 4px 0; font-size: 14px; color: #555; }
.shipment-list { display: flex; flex-direction: column; gap: 16px; }
.shipment-item { border: 1px solid #f0f0f0; border-radius: 10px; padding: 16px; display: grid; grid-template-columns: auto 1fr auto auto; gap: 8px 20px; align-items: center; }
.shipment-id { font-family: monospace; font-weight: 600; color: #667eea; font-size: 14px; }
.shipment-route { font-size: 14px; color: #333; }
.shipment-progress { grid-column: 1 / -1; display: flex; gap: 0; }
.step { display: flex; flex-direction: column; align-items: center; flex: 1; position: relative; }
.step:not(:last-child)::after { content: ''; position: absolute; top: 6px; left: 50%; width: 100%; height: 2px; background: #e0e0e0; }
.step.done::after { background: #4CAF50; }
.step-dot { width: 14px; height: 14px; border-radius: 50%; background: #e0e0e0; z-index: 1; border: 2px solid white; }
.step.done .step-dot { background: #4CAF50; }
.step.current .step-dot { background: #667eea; animation: pulse 1.5s infinite; }
.step-label { font-size: 11px; color: #888; margin-top: 4px; white-space: nowrap; }
.step.done .step-label { color: #4CAF50; }
.step.current .step-label { color: #667eea; font-weight: 600; }
.shipment-eta { font-size: 13px; color: #555; }
.shipment-qty { font-size: 13px; font-weight: 600; }
@keyframes pulse { 0%,100%{box-shadow:0 0 0 0 rgba(102,126,234,0.4)} 50%{box-shadow:0 0 0 6px rgba(102,126,234,0)} }
</style>
