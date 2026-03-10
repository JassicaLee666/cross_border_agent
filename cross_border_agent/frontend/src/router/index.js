// 更新 router，添加新增视图路由
import { createRouter, createWebHistory } from 'vue-router'
import DashboardView from '../views/DashboardView.vue'

const routes = [
  {
    path: '/',
    redirect: '/dashboard'
  },
  {
    path: '/dashboard',
    name: 'dashboard',
    component: DashboardView,
    meta: { title: '数据看板' }
  },
  {
    path: '/products',
    name: 'products',
    component: () => import('../views/ProductSelectionView.vue'),
    meta: { title: '智能选品' }
  },
  {
    path: '/listing',
    name: 'listing',
    component: () => import('../views/ListingView.vue'),
    meta: { title: 'Listing优化' }
  },
  {
    path: '/advertising',
    name: 'advertising',
    component: () => import('../views/AdvertisingView.vue'),
    meta: { title: '广告优化' }
  },
  {
    path: '/inventory',
    name: 'inventory',
    component: () => import('../views/InventoryView.vue'),
    meta: { title: '库存管理' }
  },
  {
    path: '/agent',
    name: 'agent',
    component: () => import('../views/AgentView.vue'),
    meta: { title: 'AI助手' }
  },
  {
    path: '/prediction',
    name: 'prediction',
    component: () => import('../views/PredictionView.vue'),
    meta: { title: '趋势预测' }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.afterEach((to) => {
  document.title = to.meta.title ? `${to.meta.title} - 跨境电商智能Agent` : '跨境电商智能Agent'
})

export default router
