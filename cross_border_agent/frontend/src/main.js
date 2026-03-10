// src/main.js
import { createApp } from 'vue'
import { createPinia } from 'pinia'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'
import VueECharts from 'vue-echarts'
import { use } from 'echarts/core'
import {
  CanvasRenderer,
} from 'echarts/renderers'
import {
  LineChart, BarChart, PieChart, ScatterChart, GaugeChart, RadarChart,
} from 'echarts/charts'
import {
  GridComponent, TooltipComponent, LegendComponent,
  TitleComponent, DataZoomComponent, ToolboxComponent,
  MarkLineComponent, MarkPointComponent,
} from 'echarts/components'

import App from './App.vue'
import router from './router'

// Register ECharts components
use([
  CanvasRenderer,
  LineChart, BarChart, PieChart, ScatterChart, GaugeChart, RadarChart,
  GridComponent, TooltipComponent, LegendComponent,
  TitleComponent, DataZoomComponent, ToolboxComponent,
  MarkLineComponent, MarkPointComponent,
])

const app = createApp(App)
const pinia = createPinia()

// Register Element Plus icons globally
for (const [key, component] of Object.entries(ElementPlusIconsVue)) {
  app.component(key, component)
}

app.component('v-chart', VueECharts)
app.use(pinia)
app.use(router)
app.use(ElementPlus, { size: 'default' })

app.mount('#app')
