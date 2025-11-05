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
                <div class="message-text">{{ message.content }}</div>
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
                placeholder="输入消息..."
                :rows="3"
                @keydown.enter.ctrl="sendMessage"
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
            <div class="input-hint">按 Ctrl+Enter 快速发送</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed, nextTick, watch } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Refresh, User } from '@element-plus/icons-vue'
import { useUserStore } from '@/store/user'
import { messageApi } from '@/api/message'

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
  
  // 标记为已读
  if (conversation.unreadCount > 0) {
    try {
      await messageApi.markAsRead(currentUserId.value, conversation.otherUserId)
      conversation.unreadCount = 0
      
      // 刷新全局未读消息计数
      window.dispatchEvent(new Event('refreshUnreadCount'))
    } catch (error) {
      console.error('标记已读失败:', error)
    }
  }
}

// 加载消息
const loadMessages = async (otherUserId) => {
  if (!currentUserId.value) return
  
  try {
    loadingMessages.value = true
    const response = await messageApi.getConversation(currentUserId.value, otherUserId)
    
    if (response && response.status === 'success') {
      messages.value = response.data || []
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

// 发送消息
const sendMessage = async () => {
  if (!newMessage.value.trim() || !selectedConversation.value || !currentUserId.value) return
  
  const messageContent = newMessage.value.trim() // 保存消息内容
  
  try {
    sending.value = true
    const response = await messageApi.sendMessage({
      sender_uid: currentUserId.value,
      receiver_uid: selectedConversation.value.otherUserId,
      content: messageContent,
      message_type: 'text'
    })
    
    if (response && response.status === 'success') {
      // 立即添加消息到显示列表，避免等待重新加载
      const newMessageItem = {
        mid: response.data?.mid || Date.now(),
        sender_uid: currentUserId.value,
        receiver_uid: selectedConversation.value.otherUserId,
        content: messageContent,
        message_type: 'text',
        created_at: new Date().toISOString(),
        sender_name: userStore.userInfo?.username || '我',
        receiver_name: selectedConversation.value.otherUserName
      }
      
      messages.value.push(newMessageItem) // 添加到消息列表末尾
      newMessage.value = '' // 清空输入框
      
      // 等待DOM更新后滚动到底部
      await nextTick()
      scrollToBottom()
      
      // 更新对话列表中的最后消息
      const conversation = conversations.value.find(c => c.otherUserId === selectedConversation.value.otherUserId)
      if (conversation) {
        conversation.lastMessage = messageContent
        conversation.lastMessageTime = new Date().toISOString()
      }
      
      ElMessage.success('发送成功')
    } else {
      ElMessage.error('发送失败')
    }
  } catch (error) {
    console.error('发送消息失败:', error)
    ElMessage.error('发送消息失败')
  } finally {
    sending.value = false
  }
}

// 滚动到底部
const scrollToBottom = () => {
  if (messagesContainer.value) {
    messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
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
    const response = await messageApi.getConversationList(currentUserId.value)
    
    if (response && response.status === 'success' && response.data) {
      const conversationData = response.data.conversations || []
      
      // 转换对话数据格式
      conversations.value = conversationData.map(conv => ({
        otherUserId: conv.conversation_partner_uid,
        otherUserName: conv.conversation_partner_name,
        lastMessage: conv.content,
        lastMessageTime: conv.created_at,
        unreadCount: conv.unread_count || 0,
        avatar: conv.conversation_partner_avatar // 使用对话伙伴的头像
      }))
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

// 监听路由查询参数变化
watch(() => route.query, async (newQuery) => {
  if (newQuery.userId && newQuery.userName) {
    const otherUserId = parseInt(newQuery.userId)
    const otherUserName = newQuery.userName
    
    // 检查是否已存在对话
    let conversation = conversations.value.find(c => c.otherUserId === otherUserId)
    
    if (!conversation) {
      conversation = {
        otherUserId,
        otherUserName,
        avatar: '', // 可以后续添加头像逻辑
        lastMessage: '',
        lastMessageTime: '',
        unreadCount: 0
      }
      conversations.value.unshift(conversation)
    }
    
    await selectConversation(conversation)
  }
}, { immediate: true })

onMounted(async () => {
  if (!currentUserId.value) {
    ElMessage.warning('请先登录')
    return
  }
  
  await loadConversations()
})
</script>

<style scoped>
.messages-container {
  height: 100vh;
  display: flex;
  flex-direction: column;
  background: #f5f7fa;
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
  border-top: 1px solid #e4e7ed;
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
