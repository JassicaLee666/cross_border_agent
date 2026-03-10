<template>
  <div class="listing-view">
    <div class="page-header">
      <h1>多语言 Listing 优化</h1>
      <p class="subtitle">AI 驱动的跨境商品详情页生成与优化</p>
    </div>

    <!-- 市场选择 -->
    <div class="market-tabs">
      <button
        v-for="m in markets"
        :key="m.code"
        class="market-tab"
        :class="{ active: selectedMarket === m.code }"
        @click="selectedMarket = m.code"
      >
        <span class="market-flag">{{ m.flag }}</span>
        {{ m.name }}
        <span class="market-score" :class="getScoreClass(m.score)">{{ m.score }}</span>
      </button>
    </div>

    <div class="main-grid">
      <!-- 左栏：原始输入 -->
      <div class="section-card">
        <h2>原始产品信息</h2>
        <div class="form-group">
          <label>产品名称 (中文)</label>
          <input v-model="productName" class="form-input" placeholder="例：无线降噪蓝牙耳机" />
        </div>
        <div class="form-group">
          <label>核心卖点 (每行一个)</label>
          <textarea v-model="sellingPoints" class="form-textarea" rows="5" placeholder="降噪效果出色&#10;续航40小时&#10;折叠收纳设计"></textarea>
        </div>
        <div class="form-group">
          <label>目标关键词</label>
          <div class="keyword-tags">
            <span class="tag" v-for="kw in targetKeywords" :key="kw">{{ kw }} <button @click="removeKeyword(kw)">×</button></span>
            <input v-model="newKeyword" @keydown.enter="addKeyword" class="tag-input" placeholder="输入关键词 Enter 添加" />
          </div>
        </div>
        <div class="form-group">
          <label>参考竞品 ASIN</label>
          <input v-model="refASIN" class="form-input" placeholder="B0XXXXX..." />
        </div>
        <button class="btn-generate" @click="generateListing" :disabled="generating">
          <span v-if="!generating">🤖 AI 生成 Listing</span>
          <span v-else>⏳ 生成中...</span>
        </button>
      </div>

      <!-- 右栏：生成结果 -->
      <div class="section-card">
        <div class="result-header">
          <h2>优化后 Listing ({{ currentMarket.name }})</h2>
          <div class="seo-score">
            <span class="score-label">SEO得分</span>
            <span class="score-value" :class="getScoreClass(seoScore)">{{ seoScore }}</span>
          </div>
        </div>

        <!-- 标题优化 -->
        <div class="listing-section">
          <div class="listing-label">
            <span>优化标题</span>
            <span class="char-count" :class="titleCountClass">{{ generatedTitle.length }}/200字符</span>
          </div>
          <div class="editable-field" contenteditable="true" @input="onTitleEdit">{{ generatedTitle }}</div>
          <div class="keyword-highlights">
            <span class="highlight-kw" v-for="kw in titleKeywords" :key="kw">✓ {{ kw }}</span>
          </div>
        </div>

        <!-- Bullet Points -->
        <div class="listing-section">
          <div class="listing-label">五点描述 (Bullet Points)</div>
          <div class="bullet-list">
            <div class="bullet-item" v-for="(bullet, idx) in generatedBullets" :key="idx">
              <span class="bullet-num">{{ idx + 1 }}</span>
              <div class="bullet-text" contenteditable="true">{{ bullet }}</div>
              <button class="btn-icon-sm" @click="regenerateBullet(idx)">🔄</button>
            </div>
          </div>
        </div>

        <!-- 产品描述 -->
        <div class="listing-section">
          <div class="listing-label">产品描述</div>
          <div class="editable-field description" contenteditable="true">{{ generatedDescription }}</div>
        </div>

        <!-- Search Terms -->
        <div class="listing-section">
          <div class="listing-label">
            <span>后台搜索词 (Search Terms)</span>
            <span class="char-count" :class="stCountClass">{{ generatedSearchTerms.length }}/249字节</span>
          </div>
          <div class="editable-field" contenteditable="true">{{ generatedSearchTerms }}</div>
        </div>

        <div class="action-buttons">
          <button class="btn-secondary" @click="copyListing">📋 复制全部</button>
          <button class="btn-secondary" @click="exportListing">📥 导出</button>
          <button class="btn-primary" @click="saveListing">💾 保存优化</button>
        </div>
      </div>
    </div>

    <!-- 多市场对比 -->
    <div class="section-card">
      <h2>多市场 Listing 对比</h2>
      <div class="market-comparison">
        <div class="comparison-col" v-for="m in markets" :key="m.code">
          <div class="comparison-header">
            <span>{{ m.flag }} {{ m.name }}</span>
            <span class="mini-score" :class="getScoreClass(m.score)">{{ m.score }}分</span>
          </div>
          <div class="comparison-items">
            <div class="comp-item" v-for="item in m.checkItems" :key="item.label">
              <span class="comp-status" :class="item.status">{{ item.status === 'ok' ? '✓' : item.status === 'warn' ? '!' : '✗' }}</span>
              <span>{{ item.label }}</span>
            </div>
          </div>
          <button class="btn-optimize-market" @click="optimizeMarket(m)">优化此市场</button>
        </div>
      </div>
    </div>

    <!-- A/B 测试面板 -->
    <div class="section-card">
      <h2>A/B 测试管理</h2>
      <div class="ab-tests">
        <div class="ab-test-item" v-for="test in abTests" :key="test.id">
          <div class="ab-header">
            <span class="ab-name">{{ test.name }}</span>
            <span class="ab-status" :class="test.status">{{ test.statusLabel }}</span>
          </div>
          <div class="ab-variants">
            <div class="variant" v-for="v in test.variants" :key="v.label">
              <span class="variant-label">{{ v.label }}</span>
              <div class="variant-bar">
                <div class="variant-fill" :style="{ width: v.convRate * 10 + '%', background: v.label === 'A' ? '#667eea' : '#4CAF50' }"></div>
              </div>
              <span class="variant-rate">{{ v.convRate }}% 转化</span>
              <span class="variant-winner" v-if="v.winner">🏆</span>
            </div>
          </div>
          <div class="ab-footer">
            <span>样本量: {{ test.sampleSize.toLocaleString() }}</span>
            <span>置信度: {{ test.confidence }}%</span>
            <span>剩余: {{ test.daysLeft }}天</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

const selectedMarket = ref('US')
const productName = ref('无线降噪蓝牙耳机')
const sellingPoints = ref('降噪效果出色\n续航40小时\n折叠收纳设计\n多设备同时连接')
const newKeyword = ref('')
const refASIN = ref('')
const generating = ref(false)

const targetKeywords = ref(['wireless headphones', 'noise cancelling', 'bluetooth headset', 'over ear'])

const markets = ref([
  { code: 'US', name: '美国', flag: '🇺🇸', score: 82, checkItems: [
    { label: '标题关键词覆盖', status: 'ok' }, { label: '五点描述完整', status: 'ok' },
    { label: '后台搜索词', status: 'warn' }, { label: 'A+内容', status: 'fail' }
  ]},
  { code: 'UK', name: '英国', flag: '🇬🇧', score: 74, checkItems: [
    { label: '标题关键词覆盖', status: 'ok' }, { label: '五点描述完整', status: 'warn' },
    { label: '后台搜索词', status: 'fail' }, { label: 'A+内容', status: 'fail' }
  ]},
  { code: 'DE', name: '德国', flag: '🇩🇪', score: 68, checkItems: [
    { label: '标题关键词覆盖', status: 'warn' }, { label: '五点描述完整', status: 'ok' },
    { label: '后台搜索词', status: 'fail' }, { label: 'A+内容', status: 'fail' }
  ]},
  { code: 'JP', name: '日本', flag: '🇯🇵', score: 71, checkItems: [
    { label: '标题关键词覆盖', status: 'ok' }, { label: '五点描述完整', status: 'ok' },
    { label: '后台搜索词', status: 'warn' }, { label: 'A+内容', status: 'warn' }
  ]},
])

const currentMarket = computed(() => markets.value.find(m => m.code === selectedMarket.value))
const seoScore = ref(82)

const generatedTitle = ref('Wireless Noise Cancelling Headphones, 40H Playtime Bluetooth Over-Ear Headset with Microphone, Foldable Travel Headphones for Adults')
const generatedBullets = ref([
  '🎵 ADVANCED ACTIVE NOISE CANCELLATION — Industry-leading ANC technology blocks up to 95% of ambient noise, perfect for flights, commutes, and focus work',
  '🔋 40-HOUR BATTERY LIFE — Extended playtime keeps the music going all day and night; quick charge feature provides 3 hours of use from just 15 minutes of charging',
  '🎙️ CRYSTAL CLEAR CALLS — Built-in high-sensitivity microphone with cVc 8.0 noise suppression for hands-free calling and voice assistant support',
  '🎧 PREMIUM COMFORT — Memory foam ear cushions and adjustable headband designed for all-day wear without fatigue; foldable design fits easily in any bag',
  '📱 MULTI-DEVICE CONNECTIVITY — Simultaneously connect to 2 devices via Bluetooth 5.3; compatible with iOS, Android, Windows, and Mac',
])
const generatedDescription = ref('Experience music the way it was meant to be heard with our premium wireless noise cancelling headphones. Whether you\'re commuting, traveling, or working from home, our advanced ANC technology creates your personal sound sanctuary. The 40-hour battery ensures your soundtrack never stops, while the premium memory foam ear cushions keep you comfortable for hours on end.')
const generatedSearchTerms = ref('wireless headphones noise cancelling bluetooth over ear headset with mic foldable travel headphones adults work from home gaming')

const titleKeywords = ['wireless', 'noise cancelling', 'bluetooth', 'over-ear', '40H']
const titleCountClass = computed(() => generatedTitle.value.length > 180 ? 'warn' : 'ok')
const stCountClass = computed(() => generatedSearchTerms.value.length > 240 ? 'warn' : 'ok')

const abTests = ref([
  { id: 1, name: '标题测试: 功能 vs 情感诉求', status: 'running', statusLabel: '进行中', sampleSize: 8420, confidence: 84, daysLeft: 7,
    variants: [
      { label: 'A', convRate: 4.2, winner: false },
      { label: 'B', convRate: 5.8, winner: true },
    ]},
  { id: 2, name: '主图测试: 白底 vs 场景图', status: 'completed', statusLabel: '已完成', sampleSize: 12300, confidence: 97, daysLeft: 0,
    variants: [
      { label: 'A', convRate: 3.9, winner: false },
      { label: 'B', convRate: 6.1, winner: true },
    ]},
])

const getScoreClass = (s) => s >= 80 ? 'excellent' : s >= 70 ? 'good' : 'average'
const addKeyword = () => { if (newKeyword.value.trim()) { targetKeywords.value.push(newKeyword.value.trim()); newKeyword.value = '' } }
const removeKeyword = (kw) => { targetKeywords.value = targetKeywords.value.filter(k => k !== kw) }
const generateListing = async () => { generating.value = true; setTimeout(() => { generating.value = false }, 2000) }
const regenerateBullet = (idx) => alert(`重新生成第 ${idx + 1} 条卖点`)
const copyListing = () => alert('已复制全部 Listing 内容')
const exportListing = () => alert('正在导出 Listing...')
const saveListing = () => alert('Listing 已保存！')
const optimizeMarket = (m) => alert(`正在优化 ${m.name} 市场 Listing...`)
const onTitleEdit = (e) => {}
</script>

<style scoped>
.listing-view { padding: 24px; }
.page-header { margin-bottom: 20px; }
.page-header h1 { font-size: 24px; font-weight: 700; color: #1a1a2e; }
.subtitle { color: #666; margin-top: 4px; font-size: 14px; }
.market-tabs { display: flex; gap: 8px; margin-bottom: 24px; flex-wrap: wrap; }
.market-tab { display: flex; align-items: center; gap: 6px; padding: 8px 16px; border: 2px solid #e0e0e0; border-radius: 8px; background: white; cursor: pointer; font-size: 14px; transition: all 0.2s; }
.market-tab.active { border-color: #667eea; background: #f0f0ff; color: #667eea; font-weight: 600; }
.market-flag { font-size: 18px; }
.market-score, .mini-score { padding: 1px 6px; border-radius: 8px; font-size: 11px; font-weight: 700; margin-left: 4px; }
.market-score.excellent, .mini-score.excellent { background: #e8f5e9; color: #2e7d32; }
.market-score.good, .mini-score.good { background: #fff3e0; color: #e65100; }
.market-score.average, .mini-score.average { background: #ffebee; color: #c62828; }
.main-grid { display: grid; grid-template-columns: 1fr 1.5fr; gap: 24px; margin-bottom: 24px; }
.section-card { background: white; border-radius: 12px; padding: 24px; box-shadow: 0 2px 8px rgba(0,0,0,0.08); margin-bottom: 24px; }
.section-card h2 { font-size: 18px; font-weight: 600; margin-bottom: 16px; }
.form-group { margin-bottom: 16px; }
.form-group label { display: block; font-size: 13px; font-weight: 600; color: #555; margin-bottom: 6px; }
.form-input { width: 100%; padding: 10px 12px; border: 1px solid #e0e0e0; border-radius: 8px; font-size: 14px; box-sizing: border-box; }
.form-textarea { width: 100%; padding: 10px 12px; border: 1px solid #e0e0e0; border-radius: 8px; font-size: 14px; resize: vertical; box-sizing: border-box; }
.keyword-tags { display: flex; flex-wrap: wrap; gap: 6px; padding: 8px; border: 1px solid #e0e0e0; border-radius: 8px; min-height: 44px; }
.tag { display: flex; align-items: center; gap: 4px; background: #e8eafc; color: #667eea; padding: 2px 8px; border-radius: 12px; font-size: 12px; }
.tag button { background: none; border: none; cursor: pointer; color: #667eea; line-height: 1; }
.tag-input { border: none; outline: none; font-size: 13px; flex: 1; min-width: 120px; }
.btn-generate { width: 100%; padding: 12px; background: linear-gradient(135deg, #667eea, #764ba2); color: white; border: none; border-radius: 10px; font-size: 15px; font-weight: 600; cursor: pointer; margin-top: 8px; }
.btn-generate:disabled { opacity: 0.7; cursor: not-allowed; }
.result-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.seo-score { display: flex; align-items: center; gap: 8px; }
.score-label { font-size: 13px; color: #888; }
.score-value { font-size: 24px; font-weight: 700; }
.score-value.excellent { color: #2e7d32; }
.score-value.good { color: #e65100; }
.score-value.average { color: #c62828; }
.listing-section { margin-bottom: 20px; }
.listing-label { display: flex; justify-content: space-between; align-items: center; font-size: 13px; font-weight: 600; color: #555; margin-bottom: 6px; }
.char-count.ok { color: #4CAF50; }
.char-count.warn { color: #f44336; }
.editable-field { border: 1px solid #e0e0e0; border-radius: 8px; padding: 10px 12px; font-size: 13px; line-height: 1.6; min-height: 44px; outline: none; }
.editable-field:focus { border-color: #667eea; box-shadow: 0 0 0 2px rgba(102,126,234,0.2); }
.editable-field.description { min-height: 80px; }
.keyword-highlights { display: flex; flex-wrap: wrap; gap: 4px; margin-top: 6px; }
.highlight-kw { font-size: 11px; background: #e8f5e9; color: #2e7d32; padding: 1px 6px; border-radius: 4px; }
.bullet-list { display: flex; flex-direction: column; gap: 8px; }
.bullet-item { display: flex; align-items: flex-start; gap: 8px; }
.bullet-num { width: 24px; height: 24px; background: #667eea; color: white; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 11px; flex-shrink: 0; }
.bullet-text { flex: 1; border: 1px solid #e0e0e0; border-radius: 6px; padding: 6px 10px; font-size: 12px; line-height: 1.5; outline: none; }
.btn-icon-sm { background: none; border: none; cursor: pointer; font-size: 14px; opacity: 0.6; }
.action-buttons { display: flex; gap: 8px; margin-top: 8px; }
.btn-primary { background: #667eea; color: white; border: none; padding: 8px 16px; border-radius: 8px; cursor: pointer; font-size: 14px; }
.btn-secondary { background: #f5f5f5; color: #333; border: none; padding: 8px 16px; border-radius: 8px; cursor: pointer; font-size: 14px; }
.market-comparison { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; }
.comparison-col { border: 1px solid #f0f0f0; border-radius: 10px; padding: 16px; }
.comparison-header { display: flex; justify-content: space-between; align-items: center; font-weight: 600; font-size: 14px; margin-bottom: 12px; }
.comparison-items { display: flex; flex-direction: column; gap: 8px; margin-bottom: 12px; }
.comp-item { display: flex; align-items: center; gap: 8px; font-size: 13px; }
.comp-status { width: 18px; height: 18px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 11px; font-weight: 700; flex-shrink: 0; }
.comp-status.ok { background: #e8f5e9; color: #2e7d32; }
.comp-status.warn { background: #fff3e0; color: #e65100; }
.comp-status.fail { background: #ffebee; color: #c62828; }
.btn-optimize-market { width: 100%; padding: 6px; background: #667eea; color: white; border: none; border-radius: 6px; cursor: pointer; font-size: 12px; }
.ab-tests { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
.ab-test-item { border: 1px solid #f0f0f0; border-radius: 10px; padding: 16px; }
.ab-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; }
.ab-name { font-weight: 600; font-size: 14px; }
.ab-status.running { color: #1976d2; background: #e3f2fd; padding: 2px 8px; border-radius: 12px; font-size: 12px; }
.ab-status.completed { color: #2e7d32; background: #e8f5e9; padding: 2px 8px; border-radius: 12px; font-size: 12px; }
.ab-variants { display: flex; flex-direction: column; gap: 10px; margin-bottom: 12px; }
.variant { display: flex; align-items: center; gap: 10px; }
.variant-label { width: 20px; font-weight: 700; font-size: 14px; }
.variant-bar { flex: 1; height: 8px; background: #f0f0f0; border-radius: 4px; overflow: hidden; }
.variant-fill { height: 100%; border-radius: 4px; transition: width 0.5s; }
.variant-rate { font-size: 13px; font-weight: 600; white-space: nowrap; }
.variant-winner { font-size: 16px; }
.ab-footer { display: flex; gap: 12px; font-size: 12px; color: #888; }
</style>
