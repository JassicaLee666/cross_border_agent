<template>
  <div id="app">
    <aside class="sidebar" :class="{ collapsed: sidebarCollapsed }">
      <div class="logo-area">
        <div class="logo-icon">🌐</div>
        <span class="logo-text" v-if="!sidebarCollapsed">跨境电商Agent</span>
      </div>
      <nav class="nav-menu">
        <router-link
          v-for="item in navItems"
          :key="item.path"
          :to="item.path"
          class="nav-item"
          :title="item.label"
        >
          <span class="nav-icon">{{ item.icon }}</span>
          <span class="nav-label" v-if="!sidebarCollapsed">{{ item.label }}</span>
          <span class="nav-badge" v-if="item.badge && !sidebarCollapsed">{{ item.badge }}</span>
        </router-link>
      </nav>
      <div class="sidebar-footer">
        <button class="collapse-btn" @click="sidebarCollapsed = !sidebarCollapsed">
          {{ sidebarCollapsed ? '▶' : '◀' }}
        </button>
      </div>
    </aside>

    <div class="main-container">
      <header class="top-header">
        <div class="breadcrumb">
          <span class="breadcrumb-home">🏠 首页</span>
          <span class="separator">/</span>
          <span class="breadcrumb-current">{{ currentPageTitle }}</span>
        </div>
        <div class="header-right">
          <div class="search-box">
            <input placeholder="搜索商品、ASIN、市场..." class="global-search" />
            <span class="search-icon">🔍</span>
          </div>
          <div class="notifications" @click="showNotifications = !showNotifications">
            <span>🔔</span>
            <span class="notif-count" v-if="unreadCount > 0">{{ unreadCount }}</span>
          </div>
          <div class="market-selector">
            <select v-model="selectedMarket">
              <option value="US">🇺🇸 美国站</option>
              <option value="UK">🇬🇧 英国站</option>
              <option value="DE">🇩🇪 德国站</option>
              <option value="JP">🇯🇵 日本站</option>
            </select>
          </div>
          <div class="user-info">
            <div class="avatar">👤</div>
            <span class="user-name" v-if="!isMobile">管理员</span>
          </div>
        </div>
      </header>

      <!-- 通知面板 -->
      <div class="notifications-panel" v-if="showNotifications" v-click-outside="closeNotifications">
        <div class="panel-header">
          <h3>消息通知</h3>
          <button @click="markAllRead">全部已读</button>
        </div>
        <div class="notif-list">
          <div class="notif-item" v-for="n in notifications" :key="n.id" :class="{ unread: !n.read }">
            <span class="notif-icon">{{ n.icon }}</span>
            <div class="notif-body">
              <p class="notif-text">{{ n.text }}</p>
              <span class="notif-time">{{ n.time }}</span>
            </div>
          </div>
        </div>
      </div>

      <main class="page-content">
        <router-view />
      </main>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const sidebarCollapsed = ref(false)
const selectedMarket = ref('US')
const showNotifications = ref(false)
const isMobile = ref(window.innerWidth < 768)

const navItems = [
  { path: '/dashboard', icon: '📊', label: '数据看板' },
  { path: '/products', icon: '🔍', label: '智能选品', badge: '新' },
  { path: '/listing', icon: '📝', label: 'Listing优化' },
  { path: '/advertising', icon: '📣', label: '广告优化' },
  { path: '/inventory', icon: '📦', label: '库存管理', badge: '3' },
  { path: '/prediction', icon: '📈', label: '趋势预测' },
  { path: '/agent', icon: '🤖', label: 'AI助手' },
]

const routeTitleMap = {
  '/dashboard': '数据看板',
  '/products': '智能选品分析',
  '/listing': '多语言Listing优化',
  '/advertising': '广告优化中心',
  '/inventory': '库存与供应链管理',
  '/agent': 'AI智能助手',
  '/prediction': '市场趋势预测',
}

const currentPageTitle = computed(() => routeTitleMap[route.path] || '概览')

const notifications = ref([
  { id: 1, icon: '🚨', text: 'SKU-WH-001 库存仅剩11天，请立即补货！', time: '5分钟前', read: false },
  { id: 2, icon: '📈', text: '"wireless earbuds" 搜索量本周上涨35%', time: '1小时前', read: false },
  { id: 3, icon: '💰', text: '广告活动 "SP Main" 今日ROAS达4.5x，超历史最高', time: '3小时前', read: false },
  { id: 4, icon: '⚠️', text: '竞品 B0ABC12345 降价15%，建议重新评估定价', time: '6小时前', read: true },
  { id: 5, icon: '✅', text: '昨日新上架产品审核通过，已在售', time: '昨天', read: true },
])

const unreadCount = computed(() => notifications.value.filter(n => !n.read).length)
const markAllRead = () => notifications.value.forEach(n => n.read = true)
const closeNotifications = () => { showNotifications.value = false }
</script>

<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body { font-family: -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif; background: #f5f6fa; color: #1a1a2e; }
#app { display: flex; height: 100vh; overflow: hidden; }
.sidebar { width: 220px; background: #1a1a2e; color: white; display: flex; flex-direction: column; transition: width 0.3s; flex-shrink: 0; z-index: 100; }
.sidebar.collapsed { width: 64px; }
.logo-area { display: flex; align-items: center; gap: 10px; padding: 20px 16px; border-bottom: 1px solid rgba(255,255,255,0.1); }
.logo-icon { font-size: 24px; flex-shrink: 0; }
.logo-text { font-size: 14px; font-weight: 700; white-space: nowrap; overflow: hidden; }
.nav-menu { flex: 1; padding: 12px 0; overflow-y: auto; }
.nav-item { display: flex; align-items: center; gap: 10px; padding: 12px 16px; color: rgba(255,255,255,0.7); text-decoration: none; transition: all 0.2s; position: relative; }
.nav-item:hover { background: rgba(255,255,255,0.1); color: white; }
.nav-item.router-link-active { background: linear-gradient(135deg, #667eea, #764ba2); color: white; }
.nav-icon { font-size: 18px; flex-shrink: 0; }
.nav-label { font-size: 13px; white-space: nowrap; overflow: hidden; }
.nav-badge { margin-left: auto; background: #f5576c; color: white; font-size: 10px; padding: 1px 5px; border-radius: 8px; }
.sidebar-footer { padding: 16px; border-top: 1px solid rgba(255,255,255,0.1); }
.collapse-btn { background: rgba(255,255,255,0.1); border: none; color: white; cursor: pointer; padding: 6px 10px; border-radius: 6px; font-size: 12px; width: 100%; }
.main-container { flex: 1; display: flex; flex-direction: column; overflow: hidden; }
.top-header { background: white; padding: 12px 24px; display: flex; align-items: center; justify-content: space-between; box-shadow: 0 1px 4px rgba(0,0,0,0.08); z-index: 50; flex-shrink: 0; }
.breadcrumb { font-size: 14px; color: #888; }
.breadcrumb-home { cursor: pointer; }
.separator { margin: 0 8px; }
.breadcrumb-current { color: #333; font-weight: 500; }
.header-right { display: flex; align-items: center; gap: 16px; }
.search-box { position: relative; }
.global-search { padding: 8px 32px 8px 12px; border: 1px solid #e0e0e0; border-radius: 20px; font-size: 13px; width: 220px; outline: none; }
.search-icon { position: absolute; right: 10px; top: 50%; transform: translateY(-50%); pointer-events: none; }
.notifications { position: relative; cursor: pointer; font-size: 20px; }
.notif-count { position: absolute; top: -4px; right: -6px; background: #f5576c; color: white; font-size: 10px; padding: 1px 4px; border-radius: 8px; }
.market-selector select { border: 1px solid #e0e0e0; border-radius: 8px; padding: 6px 10px; font-size: 13px; outline: none; cursor: pointer; }
.user-info { display: flex; align-items: center; gap: 8px; }
.avatar { width: 32px; height: 32px; background: linear-gradient(135deg, #667eea, #764ba2); border-radius: 50%; display: flex; align-items: center; justify-content: center; }
.user-name { font-size: 13px; font-weight: 500; }
.notifications-panel { position: absolute; top: 60px; right: 24px; width: 320px; background: white; border-radius: 12px; box-shadow: 0 8px 32px rgba(0,0,0,0.15); z-index: 200; overflow: hidden; }
.panel-header { display: flex; justify-content: space-between; align-items: center; padding: 16px; border-bottom: 1px solid #f0f0f0; }
.panel-header h3 { font-size: 15px; font-weight: 600; }
.panel-header button { background: none; border: none; color: #667eea; cursor: pointer; font-size: 13px; }
.notif-list { max-height: 320px; overflow-y: auto; }
.notif-item { display: flex; gap: 10px; padding: 12px 16px; border-bottom: 1px solid #f5f5f5; transition: background 0.2s; }
.notif-item.unread { background: #f8f9ff; }
.notif-item:hover { background: #f0f0ff; }
.notif-icon { font-size: 20px; flex-shrink: 0; }
.notif-text { font-size: 13px; color: #333; margin-bottom: 2px; }
.notif-time { font-size: 11px; color: #aaa; }
.page-content { flex: 1; overflow-y: auto; }
</style>
