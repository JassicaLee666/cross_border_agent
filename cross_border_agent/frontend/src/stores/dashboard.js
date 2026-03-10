// src/stores/dashboard.js
import { defineStore } from 'pinia'
import { dashboardAPI } from '@/api'

export const useDashboardStore = defineStore('dashboard', {
  state: () => ({
    summary: null,
    productsPerformance: [],
    adPerformance: null,
    inventoryStatus: null,
    loading: false,
    lastUpdated: null,
    wsConnection: null,
    realtimeData: null,
  }),

  getters: {
    kpis: (state) => state.summary?.data?.kpis || {},
    alerts: (state) => state.summary?.data?.alerts || {},
    topProducts: (state) => state.summary?.data?.top_products || [],
    revenueTrend: (state) => state.summary?.data?.revenue_trend || [],
  },

  actions: {
    async fetchSummary() {
      this.loading = true
      try {
        this.summary = await dashboardAPI.getSummary()
        this.lastUpdated = new Date()
      } finally {
        this.loading = false
      }
    },
    async fetchProductsPerformance() {
      const res = await dashboardAPI.getProductsPerformance()
      this.productsPerformance = res.data || []
    },
    async fetchAdPerformance() {
      this.adPerformance = await dashboardAPI.getAdPerformance()
    },
    async fetchInventoryStatus() {
      this.inventoryStatus = await dashboardAPI.getInventoryStatus()
    },
    connectWebSocket() {
      const wsUrl = `${location.protocol === 'https:' ? 'wss' : 'ws'}://${location.host}/api/v1/dashboard/ws`
      this.wsConnection = new WebSocket(wsUrl)
      this.wsConnection.onmessage = (event) => {
        this.realtimeData = JSON.parse(event.data)
      }
      this.wsConnection.onerror = () => {
        console.warn('WebSocket connection failed, using polling mode')
      }
    },
    disconnectWebSocket() {
      if (this.wsConnection) {
        this.wsConnection.close()
        this.wsConnection = null
      }
    },
  },
})
