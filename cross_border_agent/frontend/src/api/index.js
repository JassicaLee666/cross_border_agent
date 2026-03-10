// src/api/index.js
import axios from 'axios'
import { ElMessage } from 'element-plus'

const BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api/v1'

const api = axios.create({
  baseURL: BASE_URL,
  timeout: 60000,
  headers: { 'Content-Type': 'application/json' },
})

// Request interceptor
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) config.headers.Authorization = `Bearer ${token}`
    return config
  },
  (error) => Promise.reject(error)
)

// Response interceptor
api.interceptors.response.use(
  (response) => response.data,
  (error) => {
    const msg = error.response?.data?.detail || error.message || 'Request failed'
    ElMessage.error(msg)
    return Promise.reject(error)
  }
)

// ─── Product Selection ──────────────────────────────────────────────────────
export const productAPI = {
  search: (params) => api.post('/products/search', params),
  calculateProfit: (params) => api.post('/products/profit', params),
  scoreProduct: (params) => api.post('/products/score', params),
  rankProducts: (products) => api.post('/products/rank', products),
  analyzeKeywords: (params) => api.get('/products/keywords', { params }),
  getTrends: (params) => api.get('/products/trends', { params }),
}

// ─── Listing Optimization ───────────────────────────────────────────────────
export const listingAPI = {
  generate: (params) => api.post('/listing/generate', params),
  translate: (params) => api.post('/listing/translate', params),
  optimize: (params) => api.post('/listing/optimize', params),
  getLanguages: () => api.get('/listing/languages'),
}

// ─── Sales Prediction ───────────────────────────────────────────────────────
export const predictionAPI = {
  forecast: (params) => api.post('/prediction/forecast', params),
  detectExplosiveItems: (params) => api.post('/prediction/explosive-items', params),
  demoForecast: () => api.get('/prediction/demo-forecast'),
}

// ─── Advertising ────────────────────────────────────────────────────────────
export const advertisingAPI = {
  optimizeBids: (params) => api.post('/advertising/optimize-bids', params),
  analyzeABTest: (params) => api.post('/advertising/ab-test', params),
  allocateBudget: (params) => api.post('/advertising/allocate-budget', params),
  demoOptimization: () => api.get('/advertising/demo-optimization'),
}

// ─── Reviews ────────────────────────────────────────────────────────────────
export const reviewsAPI = {
  analyze: (review) => api.post('/reviews/analyze', review),
  generateReply: (params) => api.post('/reviews/generate-reply', params),
  batchAnalyze: (params) => api.post('/reviews/batch-analyze', params),
}

// ─── Inventory ──────────────────────────────────────────────────────────────
export const inventoryAPI = {
  predictStockout: (params) => api.post('/inventory/predict-stockout', params),
  calculateSafetyStock: (params) => api.post('/inventory/safety-stock', params),
  calculateEOQ: (params) => api.post('/inventory/eoq', params),
  detectSlowMovers: (params) => api.post('/inventory/slow-movers', params),
  abcAnalysis: (products) => api.post('/inventory/abc-analysis', products),
}

// ─── Supply Chain ───────────────────────────────────────────────────────────
export const supplyChainAPI = {
  evaluateSupplier: (params) => api.post('/supply-chain/evaluate-supplier', params),
  rankSuppliers: (suppliers) => api.post('/supply-chain/rank-suppliers', suppliers),
  calculateLogistics: (params) => api.post('/supply-chain/logistics-cost', params),
  recommendLogistics: (params) => api.post('/supply-chain/recommend-logistics', params),
  getLogisticsModes: () => api.get('/supply-chain/logistics-modes'),
}

// ─── Dashboard ──────────────────────────────────────────────────────────────
export const dashboardAPI = {
  getSummary: () => api.get('/dashboard/summary'),
  getProductsPerformance: () => api.get('/dashboard/products-performance'),
  getAdPerformance: () => api.get('/dashboard/ad-performance'),
  getInventoryStatus: () => api.get('/dashboard/inventory-status'),
}

// ─── AI Agent ───────────────────────────────────────────────────────────────
export const agentAPI = {
  chat: (params) => api.post('/agent/chat', params),
  fullAnalysis: (params) => api.post('/agent/full-analysis', params),
  getCapabilities: () => api.get('/agent/capabilities'),
  clearMemory: () => api.delete('/agent/memory'),
}

export default api
