<!-- src/views/AgentView.vue — AI Chat Interface -->
<template>
  <div class="agent-view">
    <div class="page-title"><el-icon><ChatRound /></el-icon> AI 智能助手</div>

    <el-row :gutter="16">
      <!-- Chat Panel -->
      <el-col :span="16">
        <div class="page-card chat-panel">
          <!-- Messages -->
          <div class="messages-container" ref="messagesRef">
            <div v-for="(msg, i) in messages" :key="i" :class="['message', msg.role]">
              <div class="avatar">
                <el-avatar v-if="msg.role === 'assistant'" size="small" style="background: #667eea">
                  🤖
                </el-avatar>
                <el-avatar v-else size="small" style="background: #48bb78">👤</el-avatar>
              </div>
              <div class="bubble" v-html="renderMarkdown(msg.content)" />
            </div>
            <div v-if="agentLoading" class="message assistant">
              <div class="avatar"><el-avatar size="small" style="background: #667eea">🤖</el-avatar></div>
              <div class="bubble typing">
                <span></span><span></span><span></span>
              </div>
            </div>
          </div>

          <!-- Input -->
          <div class="input-area">
            <el-input
              v-model="userInput"
              type="textarea"
              :rows="2"
              placeholder="输入您的问题... 例如：帮我分析无线耳机市场"
              resize="none"
              @keydown.ctrl.enter="sendMessage"
            />
            <div class="input-actions">
              <el-button text @click="clearChat">清除对话</el-button>
              <el-button
                type="primary"
                :loading="agentLoading"
                :disabled="!userInput.trim()"
                @click="sendMessage"
              >
                发送 <kbd>Ctrl+↵</kbd>
              </el-button>
            </div>
          </div>
        </div>
      </el-col>

      <!-- Quick Actions -->
      <el-col :span="8">
        <div class="page-card">
          <div class="card-title">⚡ 快捷指令</div>
          <div class="quick-actions">
            <el-button
              v-for="action in quickActions"
              :key="action.text"
              class="quick-action-btn"
              @click="useQuickAction(action.prompt)"
            >
              <span class="action-emoji">{{ action.emoji }}</span>
              <span>{{ action.text }}</span>
            </el-button>
          </div>
        </div>

        <div class="page-card capabilities-card">
          <div class="card-title">🧠 能力列表</div>
          <el-tag
            v-for="cap in capabilities"
            :key="cap"
            class="capability-tag"
            effect="light"
            type="info"
          >
            {{ cap }}
          </el-tag>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, nextTick, onMounted } from 'vue'
import { agentAPI } from '@/api'
import { marked } from 'marked'
import { ElMessage } from 'element-plus'

const userInput = ref('')
const agentLoading = ref(false)
const messagesRef = ref(null)
const capabilities = ref([])

const messages = ref([
  {
    role: 'assistant',
    content: `# 👋 你好！我是 CrossBorder AI Agent

我可以帮您：
- 🔍 **市场分析** — 搜索竞品、计算机会评分
- 💰 **利润计算** — 详细的成本与利润分解
- 📝 **Listing生成** — 多语言 SEO 优化内容
- 📈 **销量预测** — Prophet/ARIMA 时序预测
- 📦 **库存预警** — 缺货日期预测与补货建议
- 💡 **广告优化** — PID 出价自动调整

请输入您的问题，或点击右侧快捷指令开始！`,
  },
])

const quickActions = [
  { emoji: '🔍', text: '分析无线耳机市场', prompt: '帮我分析亚马逊美国市场的无线耳机竞争格局，包括价格、评分和市场机会' },
  { emoji: '💰', text: '计算产品利润', prompt: '帮我计算一个售价$29.99、成本$8、头程$2的FBA产品的利润' },
  { emoji: '📝', text: '生成英文Listing', prompt: '为USB-C 7口集线器生成亚马逊英文Listing，包括标题、5个卖点和产品描述' },
  { emoji: '📈', text: '预测30天销量', prompt: '基于以下销量数据预测未来30天销量：过去7天分别是 50,55,48,62,70,68,75' },
  { emoji: '📦', text: '库存预警分析', prompt: '当前库存200件，每日销量15件，供货商交期30天，帮我分析库存风险' },
  { emoji: '🌟', text: '差评回复生成', prompt: '为这个2星差评生成专业回复："The product broke after 2 weeks, very disappointed"' },
]

function renderMarkdown(text) {
  return marked(text || '')
}

async function sendMessage() {
  const msg = userInput.value.trim()
  if (!msg || agentLoading.value) return

  messages.value.push({ role: 'user', content: msg })
  userInput.value = ''
  agentLoading.value = true
  await scrollToBottom()

  try {
    const res = await agentAPI.chat({ message: msg })
    messages.value.push({ role: 'assistant', content: res.data.response })
  } catch (e) {
    messages.value.push({ role: 'assistant', content: '⚠️ 抱歉，处理请求时出现错误，请重试。' })
  } finally {
    agentLoading.value = false
    await scrollToBottom()
  }
}

function useQuickAction(prompt) {
  userInput.value = prompt
  sendMessage()
}

async function clearChat() {
  messages.value = messages.value.slice(0, 1) // keep welcome message
  await agentAPI.clearMemory()
  ElMessage.success('对话已清除')
}

async function scrollToBottom() {
  await nextTick()
  if (messagesRef.value) {
    messagesRef.value.scrollTop = messagesRef.value.scrollHeight
  }
}

onMounted(async () => {
  try {
    const res = await agentAPI.getCapabilities()
    capabilities.value = res.data?.capabilities || []
  } catch {}
})
</script>

<style scoped lang="scss">
.chat-panel { display: flex; flex-direction: column; height: calc(100vh - 180px); padding: 0; overflow: hidden; }

.messages-container {
  flex: 1; overflow-y: auto; padding: 20px;
  display: flex; flex-direction: column; gap: 16px;
}

.message {
  display: flex; gap: 12px; align-items: flex-start;
  &.user { flex-direction: row-reverse; }
  .bubble {
    max-width: 75%; background: #f7fafc; border-radius: 12px;
    padding: 12px 16px; font-size: 14px; line-height: 1.6;
    box-shadow: 0 1px 3px rgba(0,0,0,0.06);
    :deep(h1,h2,h3) { margin: 8px 0 4px; }
    :deep(ul,ol) { padding-left: 20px; }
    :deep(code) { background: #edf2f7; padding: 2px 5px; border-radius: 4px; font-size: 12px; }
    :deep(pre) { background: #2d3748; color: #e2e8f0; padding: 12px; border-radius: 8px; overflow-x: auto; }
  }
  &.user .bubble { background: #667eea; color: #fff; }
  &.assistant .bubble { background: #fff; border: 1px solid #e2e8f0; }
}

.typing {
  display: flex; align-items: center; gap: 4px; padding: 16px !important;
  span {
    width: 8px; height: 8px; background: #a0aec0; border-radius: 50%;
    animation: bounce 1.4s infinite ease-in-out;
    &:nth-child(2) { animation-delay: 0.2s; }
    &:nth-child(3) { animation-delay: 0.4s; }
  }
}
@keyframes bounce { 0%, 80%, 100% { transform: scale(0); } 40% { transform: scale(1); } }

.input-area {
  padding: 16px; border-top: 1px solid #e2e8f0;
  .input-actions { display: flex; justify-content: flex-end; align-items: center; gap: 8px; margin-top: 8px; }
  kbd { background: #edf2f7; border-radius: 4px; padding: 1px 4px; font-size: 11px; }
}

.card-title { font-size: 15px; font-weight: 600; margin-bottom: 12px; display: block; }

.quick-actions { display: flex; flex-direction: column; gap: 8px; }
.quick-action-btn {
  width: 100%; justify-content: flex-start; gap: 8px; text-align: left;
  height: auto; padding: 8px 12px; white-space: normal;
  .action-emoji { font-size: 16px; }
}

.capabilities-card { margin-top: 16px; }
.capability-tag { margin: 4px; }
</style>
