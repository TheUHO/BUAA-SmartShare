<template>
  <div class="messages-container">
    <div class="page-header">
      <h1>消息中心</h1>
    </div>

    <div class="messages-content">
      <!-- 对话列表 -->
      <div class="conversations-list">
        <div class="conversations-header">
          <h3>对话列表</h3>
          <el-button @click="refreshConversations" :icon="Refresh" circle size="small" />
        </div>

        <div v-if="conversations.length === 0" class="empty-state">
          <el-empty description="暂无对话" />
        </div>

        <div
          v-for="conversation in conversations"
          :key="conversation.otherUserId"
          class="conversation-item"
          :class="{ active: selectedConversation?.otherUserId === conversation.otherUserId }"
          @click="selectConversation(conversation)"
        >
          <el-avatar
            :size="40"
            :src="conversation.avatar"
            :icon="User"
          />
          <div class="conversation-info">
            <div class="user-name">{{ conversation.otherUserName }}</div>
            <div class="last-message">{{ conversation.lastMessage || '暂无消息' }}</div>
          </div>
          <div class="conversation-meta">
            <div class="time">{{ formatTime(conversation.lastMessageTime) }}</div>
            <el-badge
              v-if="conversation.unreadCount > 0"
              :value="conversation.unreadCount"
              type="danger"
            />
          </div>
        </div>
      </div>

      <!-- 聊天区域 -->
      <div class="chat-area">
        <div v-if="!selectedConversation" class="no-conversation">
          <el-empty description="请选择一个对话开始聊天" />
        </div>

        <div v-else class="chat-content">
          <!-- 聊天头部 -->
          <div class="chat-header">
            <el-avatar
              :size="32"
              :src="selectedConversation.avatar"
              :icon="User"
            />
            <h3>{{ selectedConversation.otherUserName }}</h3>
          </div>

          <!-- 消息列表 -->
          <div class="messages-list" ref="messagesContainer" v-loading="loadingMessages">
            <div
              v-for="message in messages"
              :key="message.mid"
              class="message-item"
              :class="{ 'own-message': message.sender_uid === currentUserId }"
            >
              <el-avatar
                v-if="message.sender_uid !== currentUserId"
                :size="32"
                :src="message.sender_avatar || selectedConversation.avatar"
                :icon="User"
                class="message-avatar"
              />
              <div class="message-content">
                <div class="message-text" v-html="renderMessage(message.content)"></div>
                <div class="message-time">{{ formatTime(message.created_at) }}</div>
              </div>
              <el-avatar
                v-if="message.sender_uid === currentUserId"
                :size="32"
                :src="userStore.userInfo?.avatar_url"
                :icon="User"
                class="message-avatar"
              />
            </div>

            <div v-if="messages.length === 0" class="no-messages">
              <el-empty description="暂无消息，开始聊天吧！" />
            </div>
          </div>

          <!-- 消息输入 -->
          <div class="message-input-area">
            <div class="input-wrapper">
              <el-input
                v-model="newMessage"
                type="textarea"
                placeholder="输入消息... (Enter发送, Shift+Enter换行)"
                :autosize="{ minRows: 1, maxRows: 8 }"
                @keydown="handleMessageKeydown"
                :disabled="sending"
              />
              <el-button
                type="primary"
                @click="sendMessage"
                :disabled="!newMessage.trim() || sending"
                :loading="sending"
                class="send-button"
              >
                发送
              </el-button>
            </div>
            <div class="input-hint">按 Enter 快速发送，Shift+Enter 换行</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, computed, nextTick, watch } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Refresh, User } from '@element-plus/icons-vue'
import { useUserStore } from '@/store/user'
import { messageApi } from '@/api/index'
import websocketService from '@/utils/websocket'
import { renderMarkdown } from '@/utils/markdown'

const route = useRoute()
const userStore = useUserStore()

const conversations = ref([])
const selectedConversation = ref(null)
const messages = ref([])
const newMessage = ref('')
const messagesContainer = ref(null)
const loadingMessages = ref(false)
const sending = ref(false)

const currentUserId = computed(() => userStore.userInfo?.uid)

// 选择对话
const selectConversation = async (conversation) => {
  selectedConversation.value = conversation
  await loadMessages(conversation.otherUserId)

  // 标记为已读：优先 WebSocket 通知，随后调用后端 HTTP 接口以保证持久化。
  try {
    if (conversation.unreadCount > 0) {
      // WebSocket 通知（如果可用）
      if (websocketService.isConnected()) {
        const messageIds = messages.value
          .filter(m => m.sender_uid !== currentUserId.value && !m.is_read)
          .map(m => m.mid)
        if (messageIds.length > 0) websocketService.markAsRead(messageIds)
      }

      // 调用后端标记接口，参数为 sender_uid (otherUser) 和 receiver_uid (currentUser)
      await messageApi.markAsRead(conversation.otherUserId, currentUserId.value)

      // 本地更新对话未读数并刷新顶部未读数
      conversation.unreadCount = 0
      window.dispatchEvent(new Event('refreshUnreadCount'))
    }
  } catch (error) {
    console.error('标记已读失败:', error)
  }
}

// 加载消息
const loadMessages = async (otherUserId) => {
  if (!currentUserId.value) return

  try {
    loadingMessages.value = true
    const response = await messageApi.getConversation(currentUserId.value, otherUserId)

    if (response && response.status === 'success') {
      // 后端返回 { status: 'success', data: { messages: [...] } }
      const msgs = response.data.messages || []
      // 确保按时间正序（从旧到新）排列
      msgs.sort((a, b) => new Date(a.created_at) - new Date(b.created_at))
      messages.value = msgs
      await nextTick()
      scrollToBottom()
    } else {
      messages.value = []
    }
  } catch (error) {
    console.error('加载消息失败:', error)
    ElMessage.error('加载消息失败')
    messages.value = []
  } finally {
    loadingMessages.value = false
  }
}

// 将消息文本转换为安全的 HTML（支持 Markdown 样式的常用语法并保留换行）
// 使用共享的 renderMarkdown 函数来渲染消息内容（已包含转义和换行处理）
const renderMessage = (text) => {
  if (!text && text !== 0) return ''
  return renderMarkdown(text)
}

// 发送消息 - 使用WebSocket（如果连接）或HTTP API（备选）
const sendMessage = async () => {
  if (!newMessage.value.trim() || !selectedConversation.value || !currentUserId.value) return

  const messageContent = newMessage.value.trim()

  try {
    sending.value = true

    // 首先尝试使用WebSocket发送
    if (websocketService.isConnected()) {
      websocketService.sendMessage(selectedConversation.value.otherUserId, messageContent)
    } else {
      // 备选：使用HTTP API
      const response = await messageApi.sendMessage({
        sender_uid: currentUserId.value,
        receiver_uid: selectedConversation.value.otherUserId,
        content: messageContent
      })

      if (response && response.status === 'success') {
        ElMessage.success('发送成功')
      } else {
        throw new Error('发送失败')
      }
    }

    // 立即添加消息到显示列表
    const newMessageItem = {
      mid: Date.now(),
      sender_uid: currentUserId.value,
      receiver_uid: selectedConversation.value.otherUserId,
      content: messageContent,
      created_at: new Date().toISOString(),
      is_read: true
    }

    messages.value.push(newMessageItem)
    newMessage.value = ''

    await nextTick()
    scrollToBottom()

    // 更新对话列表
    const conversation = conversations.value.find(
      c => c.otherUserId === selectedConversation.value.otherUserId
    )
    if (conversation) {
      conversation.lastMessage = messageContent
      conversation.lastMessageTime = new Date().toISOString()
    }
  } catch (error) {
    console.error('发送消息失败:', error)
    ElMessage.error('发送消息失败')
  } finally {
    sending.value = false
  }
}

// 处理消息输入框快捷键
const handleMessageKeydown = (event) => {
  if (event.key === 'Enter') {
    // 如果按下Shift+Enter，允许换行（浏览器默认行为）
    if (event.shiftKey) {
      return
    }
    // 否则发送消息
    event.preventDefault()
    sendMessage()
  }
}

// 滚动到底部
const scrollToBottom = () => {
  if (messagesContainer.value) {
    setTimeout(() => {
      messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
    }, 0)
  }
}

// 格式化时间
const formatTime = (timeStr) => {
  if (!timeStr) return ''
  const date = new Date(timeStr)
  const now = new Date()
  const diff = now - date

  if (diff < 60000) return '刚刚'
  if (diff < 3600000) return Math.floor(diff / 60000) + '分钟前'
  if (diff < 86400000) return Math.floor(diff / 3600000) + '小时前'
  if (diff < 604800000) return Math.floor(diff / 86400000) + '天前'

  return date.toLocaleDateString('zh-CN')
}

// 加载对话列表
const loadConversations = async () => {
  if (!currentUserId.value) return

  try {
    // 调用新的 API 方法获取当前用户的所有对话列表
    const response = await messageApi.getConversations(currentUserId.value)

    if (response && response.status === 'success') {
      const rawConversations = response.data.conversations || []
      conversations.value = rawConversations.map(c => ({
        otherUserId: c.other_user_uid,
        otherUserName: c.other_username,
        avatar: c.other_avatar_url || `https://api.dicebear.com/7.x/avataaars/svg?seed=${c.other_user_name}`,
        lastMessage: c.last_message,
        lastMessageTime: c.last_message_time,
        unreadCount: c.unread_count
      }))
      console.log(`加载了 ${conversations.value.length} 个对话`)
    } else {
      conversations.value = []
    }
  } catch (error) {
    console.error('加载对话列表失败:', error)
    conversations.value = []
  }
}

// 刷新对话列表
const refreshConversations = async () => {
  await loadConversations()
}

// WebSocket消息处理
const handleWebSocketMessage = (message) => {
  const type = message.type

  if (type === 'new_message' && message.data) {
    const msg = message.data
    // 仅在当前选中对话对应时添加
    if (
      selectedConversation.value &&
      ((msg.sender_uid === selectedConversation.value.otherUserId &&
        msg.receiver_uid === currentUserId.value) ||
        (msg.sender_uid === currentUserId.value &&
          msg.receiver_uid === selectedConversation.value.otherUserId))
    ) {
      if (!messages.value.find(m => m.mid === msg.mid)) {
        messages.value.push(msg)
        scrollToBottom()
      }
    }

    // 更新对话列表
    const conversation = conversations.value.find(
      c =>
        (msg.sender_uid === c.otherUserId && msg.receiver_uid === currentUserId.value) ||
        (msg.sender_uid === currentUserId.value && msg.receiver_uid === c.otherUserId)
    )
    if (conversation) {
      conversation.lastMessage = msg.content
      conversation.lastMessageTime = msg.created_at
      if (msg.sender_uid !== currentUserId.value) {
        conversation.unreadCount = (conversation.unreadCount || 0) + 1
        // 刷新顶部未读数
        window.dispatchEvent(new Event('refreshUnreadCount'))
      }
    }
  } else if (type === 'read_marked') {
    console.log('消息已标记为已读')
  } else if (type === 'error') {
    ElMessage.error(message.message || '发生错误')
  }
}

onMounted(async () => {
  if (!currentUserId.value) {
    ElMessage.warning('请先登录')
    return
  }

  // 加载对话列表
  await loadConversations()

  // 检查URL参数，如果有指定用户，则选中或创建对话
  const targetUserId = route.query.userId
  const targetUserName = route.query.userName

  if (targetUserId) {
    const targetUid = parseInt(targetUserId)
    if (!isNaN(targetUid)) {
      const existingConv = conversations.value.find(c => c.otherUserId === targetUid)

      if (existingConv) {
        selectConversation(existingConv)
      } else {
        // 创建临时对话
        const newConv = {
          otherUserId: targetUid,
          otherUserName: targetUserName || `用户 ${targetUid}`,
          avatar: `https://api.dicebear.com/7.x/avataaars/svg?seed=${targetUserName}`,
          lastMessage: '',
          lastMessageTime: new Date().toISOString(),
          unreadCount: 0
        }
        conversations.value.unshift(newConv)
        selectConversation(newConv)
      }
    }
  }

  // 连接WebSocket
  websocketService.connect(currentUserId.value)
  websocketService.on('new_message', handleWebSocketMessage)
  websocketService.on('error', (error) => {
    console.error('WebSocket错误:', error)
  })
})

onUnmounted(() => {
  websocketService.off('new_message', handleWebSocketMessage)
  // 保持连接以接收离线消息，但可选择断开
  // websocketService.disconnect()
})
</script>

<style scoped>
.messages-container {
  max-width: 1100px;
  margin: 20px auto;
  height: calc(100vh - 120px); /* 降低页面高度，便于在单页显示更多内容 */
  display: flex;
  flex-direction: column;
  background: #f5f7fa;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 6px 18px rgba(0,0,0,0.08);
}

.page-header {
  padding: 16px 24px;
  background: white;
  border-bottom: 1px solid #e4e7ed;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.page-header h1 {
  margin: 0;
  color: #303133;
  font-size: 20px;
  font-weight: 600;
}

.messages-content {
  flex: 1;
  display: flex;
  overflow: hidden;
}

/* 对话列表样式 */
.conversations-list {
  width: 320px;
  background: white;
  border-right: 1px solid #e4e7ed;
  display: flex;
  flex-direction: column;
  /* 固定宽度，避免在窄屏或布局变动时膨胀 */
  flex: 0 0 320px;
  overflow-y: auto;
}

.conversations-header {
  padding: 16px 20px;
  border-bottom: 1px solid #e4e7ed;
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: #fafafa;
}

.conversations-header h3 {
  margin: 0;
  color: #303133;
  font-size: 16px;
}

.empty-state {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px 20px;
}

.conversation-item {
  padding: 16px 20px;
  border-bottom: 1px solid #f0f0f0;
  cursor: pointer;
  transition: all 0.2s;
  display: flex;
  align-items: center;
  gap: 12px;
}

.conversation-item:hover {
  background-color: #f5f7fa;
}

.conversation-item.active {
  background-color: #e3f2fd;
  border-right: 3px solid #409eff;
}

.conversation-info {
  flex: 1;
  min-width: 0;
}

.user-name {
  font-weight: 500;
  color: #303133;
  margin-bottom: 4px;
  font-size: 14px;
}

.last-message {
  font-size: 12px;
  color: #909399;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.conversation-meta {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 4px;
}

.time {
  font-size: 11px;
  color: #c0c4cc;
}

/* 聊天区域样式 */
.chat-area {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: white;
}

.no-conversation {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
}

.chat-content {
  flex: 1;
  display: flex;
  flex-direction: column;
}

/* 在 flex 布局中允许子节点正确收缩并启用内部滚动 */
.chat-content,
.messages-list {
  min-height: 0;
}

.chat-header {
  padding: 16px 24px;
  border-bottom: 1px solid #e4e7ed;
  background: #fafafa;
  display: flex;
  align-items: center;
  gap: 12px;
}

.chat-header h3 {
  margin: 0;
  color: #303133;
  font-size: 16px;
  font-weight: 500;
}

.messages-list {
  flex: 1;
  padding: 20px 24px;
  overflow-y: auto;
  background: #f8f9fb;
}

.no-messages {
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.message-item {
  margin-bottom: 16px;
  display: flex;
  align-items: flex-end;
  gap: 8px;
}

.message-item.own-message {
  justify-content: flex-end;
}

.message-avatar {
  flex-shrink: 0;
}

.message-content {
  max-width: 70%;
  background: white;
  padding: 12px 16px;
  border-radius: 12px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
  position: relative;
}

.own-message .message-content {
  background: #409eff;
  color: white;
}

.message-text {
  margin-bottom: 6px;
  line-height: 1.5;
  word-wrap: break-word;
}

.message-time {
  font-size: 11px;
  opacity: 0.7;
}

.message-input-area {
  padding: 16px 24px;
  border-bottom: 1px solid #e4e7ed;
  background: white;
}

.input-wrapper {
  display: flex;
  gap: 12px;
  align-items: flex-end;
}

.input-wrapper .el-textarea {
  flex: 1;
}

.send-button {
  height: 40px;
  padding: 0 20px;
}

.input-hint {
  margin-top: 8px;
  font-size: 12px;
  color: #909399;
  text-align: right;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .conversations-list {
    width: 100%;
    position: absolute;
    z-index: 10;
    height: 100%;
  }

  .chat-area {
    display: none;
  }

  .conversation-item.active + .chat-area {
    display: flex;
  }
}
</style>
