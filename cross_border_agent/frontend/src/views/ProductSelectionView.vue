<!-- src/views/ProductSelectionView.vue -->
<template>
  <div class="product-selection">
    <div class="page-title"><el-icon><Search /></el-icon> 智能选品分析</div>

    <el-row :gutter="16">
      <!-- Search Panel -->
      <el-col :span="8">
        <div class="page-card">
          <div class="card-title">🔍 市场搜索</div>
          <el-form :model="searchForm" label-position="top" @submit.prevent="searchMarket">
            <el-form-item label="关键词">
              <el-input v-model="searchForm.keyword" placeholder="如：wireless earbuds" clearable />
            </el-form-item>
            <el-form-item label="市场">
              <el-select v-model="searchForm.marketplace" style="width: 100%">
                <el-option v-for="m in marketplaces" :key="m.value" :label="m.label" :value="m.value" />
              </el-select>
            </el-form-item>
            <el-form-item label="最大结果数">
              <el-slider v-model="searchForm.top_n" :min="5" :max="30" :step="5" show-stops />
            </el-form-item>
            <el-button type="primary" native-type="submit" :loading="loading" style="width: 100%">
              🚀 开始分析
            </el-button>
          </el-form>

          <!-- Profit Calculator -->
          <el-divider>💰 利润快算</el-divider>
          <el-form :model="profitForm" label-position="top" @submit.prevent="calculateProfit">
            <el-row :gutter="8">
              <el-col :span="12">
                <el-form-item label="售价($)">
                  <el-input-number v-model="profitForm.selling_price" :min="0" :precision="2" style="width: 100%" />
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="成本($)">
                  <el-input-number v-model="profitForm.product_cost" :min="0" :precision="2" style="width: 100%" />
                </el-form-item>
              </el-col>
            </el-row>
            <el-form-item label="头程运费($)">
              <el-input-number v-model="profitForm.shipping_to_warehouse" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
            <el-button type="success" native-type="submit" :loading="profitLoading" style="width: 100%">
              计算利润
            </el-button>
          </el-form>

          <!-- Profit Result -->
          <div v-if="profitResult" class="profit-result">
            <el-descriptions :column="2" size="small" border>
              <el-descriptions-item label="净利润">
                <span :class="profitResult.profitability.net_profit > 0 ? 'text-green' : 'text-red'">
                  ${{ profitResult.profitability.net_profit }}
                </span>
              </el-descriptions-item>
              <el-descriptions-item label="利润率">
                <span :class="profitResult.profitability.profit_margin_pct >= 20 ? 'text-green' : 'text-orange'">
                  {{ profitResult.profitability.profit_margin_pct }}%
                </span>
              </el-descriptions-item>
              <el-descriptions-item label="ROI">{{ profitResult.profitability.roi_pct }}%</el-descriptions-item>
              <el-descriptions-item label="月净利">
                ${{ profitResult.monthly_projections.monthly_net_profit }}
              </el-descriptions-item>
            </el-descriptions>
            <el-tag :type="profitResult.viability.status === 'excellent' ? 'success' : profitResult.viability.status === 'good' ? 'warning' : 'danger'" style="margin-top: 8px; width: 100%; justify-content: center;">
              {{ profitResult.viability.emoji }} {{ profitResult.viability.recommendation }}
            </el-tag>
          </div>
        </div>
      </el-col>

      <!-- Results Panel -->
      <el-col :span="16">
        <div class="page-card" v-if="analysisResult">
          <!-- Summary -->
          <el-row :gutter="12" class="mb-3">
            <el-col :span="6">
              <el-statistic title="机会评分" :value="analysisResult.opportunity_score" suffix="/100">
                <template #prefix><el-icon><TrendCharts /></el-icon></template>
              </el-statistic>
            </el-col>
            <el-col :span="6">
              <el-statistic title="平均售价" :value="analysisResult.price_analysis?.mean" prefix="$" :precision="2" />
            </el-col>
            <el-col :span="6">
              <el-statistic title="平均评分" :value="analysisResult.rating_analysis?.avg_rating" :precision="1" suffix="⭐" />
            </el-col>
            <el-col :span="6">
              <el-statistic title="竞争壁垒">
                <template #default>
                  <el-tag :type="barrierTagType(analysisResult.entry_barrier?.level)">
                    {{ analysisResult.entry_barrier?.level }}
                  </el-tag>
                </template>
              </el-statistic>
            </el-col>
          </el-row>

          <!-- Recommendations -->
          <el-alert
            v-for="(rec, i) in analysisResult.recommendations"
            :key="i"
            :title="rec"
            :type="rec.includes('🟢') ? 'success' : rec.includes('🔴') ? 'error' : 'warning'"
            :closable="false"
            show-icon
            class="mb-2"
          />

          <!-- Products Table -->
          <el-table :data="analysisResult.products" stripe border>
            <el-table-column prop="title" label="产品标题" min-width="200">
              <template #default="{ row }">
                <a :href="row.url" target="_blank" class="product-link">
                  {{ row.title?.slice(0, 60) }}...
                </a>
              </template>
            </el-table-column>
            <el-table-column prop="price" label="售价" width="80">
              <template #default="{ row }">${{ row.price?.toFixed(2) }}</template>
            </el-table-column>
            <el-table-column prop="rating" label="评分" width="80">
              <template #default="{ row }">⭐ {{ row.rating }}</template>
            </el-table-column>
            <el-table-column prop="review_count" label="评论数" width="90" />
            <el-table-column prop="monthly_sales_estimate" label="月销量估计" width="110" />
          </el-table>
        </div>

        <el-empty v-else description="输入关键词开始分析市场" style="padding: 60px 0" />
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { productAPI } from '@/api'
import { ElMessage } from 'element-plus'

const loading = ref(false)
const profitLoading = ref(false)
const analysisResult = ref(null)
const profitResult = ref(null)

const searchForm = reactive({ keyword: 'wireless earbuds', marketplace: 'US', top_n: 10 })
const profitForm = reactive({ selling_price: 29.99, product_cost: 8.00, shipping_to_warehouse: 2.00 })

const marketplaces = [
  { value: 'US', label: '🇺🇸 Amazon US' },
  { value: 'UK', label: '🇬🇧 Amazon UK' },
  { value: 'DE', label: '🇩🇪 Amazon DE' },
  { value: 'JP', label: '🇯🇵 Amazon JP' },
]

async function searchMarket() {
  if (!searchForm.keyword) return ElMessage.warning('请输入关键词')
  loading.value = true
  try {
    const res = await productAPI.search(searchForm)
    analysisResult.value = res.data
    ElMessage.success(`分析完成，找到 ${res.data.total_competitors} 个竞品`)
  } catch (e) {
    ElMessage.error('分析失败，请重试')
  } finally {
    loading.value = false
  }
}

async function calculateProfit() {
  profitLoading.value = true
  try {
    const res = await productAPI.calculateProfit(profitForm)
    profitResult.value = res.data
  } finally {
    profitLoading.value = false
  }
}

function barrierTagType(level) {
  return level === 'Low' ? 'success' : level === 'High' ? 'danger' : 'warning'
}
</script>

<style scoped lang="scss">
.card-title { font-size: 15px; font-weight: 600; margin-bottom: 16px; display: block; }
.profit-result { margin-top: 12px; }
.text-green { color: #48bb78; font-weight: 600; }
.text-red { color: #f56565; font-weight: 600; }
.text-orange { color: #ed8936; font-weight: 600; }
.mb-2 { margin-bottom: 8px; }
.mb-3 { margin-bottom: 16px; }
.product-link { color: #667eea; text-decoration: none; font-size: 13px; &:hover { text-decoration: underline; } }
</style>
