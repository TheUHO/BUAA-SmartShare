<template>
  <div class="messages-page">
    <div class="page-header">
      <h1>消息中心</h1>
      <p>管理您的私信和系统通知</p>
    </div>

    <div class="messages-container">
      <!-- 会话列表 -->
      <div class="conversations-list">
        <div class="list-header">
          <h3>对话列表</h3>
          <el-button size="small" type="primary" @click="startNewConversation">
            新建对话
          </el-button>
        </div>
        
        <div class="conversation-items">
          <div 
            v-for="conversation in conversations" 
            :key="conversation.id"
            :class="['conversation-item', { active: activeConversation === conversation.id }]"
            @click="selectConversation(conversation.id)"
          >
            <el-avatar :size="40" :src="conversation.avatar">
              {{ conversation.username.charAt(0) }}
            </el-avatar>
            <div class="conversation-info">
              <div class="username">{{ conversation.username }}</div>
              <div class="last-message">{{ conversation.lastMessage }}</div>
              <div class="time">{{ conversation.time }}</div>
            </div>
            <el-badge v-if="conversation.unread > 0" :value="conversation.unread" />
          </div>
        </div>
      </div>

      <!-- 消息内容区 -->
      <div class="messages-content">
        <div v-if="!activeConversation" class="no-conversation">
          <el-empty description="请选择一个对话开始聊天" />
        </div>
        
        <div v-else class="chat-area">
          <!-- 聊天头部 -->
          <div class="chat-header">
            <el-avatar :size="32" :src="currentConversation?.avatar">
              {{ currentConversation?.username?.charAt(0) }}
            </el-avatar>
            <span class="chat-username">{{ currentConversation?.username }}</span>
          </div>

          <!-- 消息列表 -->
          <div class="messages-list" ref="messagesList">
            <div 
              v-for="message in currentMessages" 
              :key="message.id"
              :class="['message-item', message.isSelf ? 'self' : 'other']"
            >
              <el-avatar v-if="!message.isSelf" :size="32" :src="message.avatar">
                {{ message.username?.charAt(0) }}
              </el-avatar>
              <div class="message-content">
                <div class="message-text">{{ message.content }}</div>
                <div class="message-time">{{ message.time }}</div>
              </div>
              <el-avatar v-if="message.isSelf" :size="32" :src="userStore.userInfo?.avatar">
                {{ userStore.userInfo?.username?.charAt(0) }}
              </el-avatar>
            </div>
          </div>

          <!-- 消息输入 -->
          <div class="message-input">
            <el-input
              v-model="newMessage"
              type="textarea"
              :rows="2"
              placeholder="输入消息..."
              @keydown.ctrl.enter="sendMessage"
            />
            <el-button type="primary" @click="sendMessage" :disabled="!newMessage.trim()">
              发送
            </el-button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, nextTick } from 'vue'
import { useUserStore } from '@/store/user'
import { ElMessage } from 'element-plus'

const userStore = useUserStore()

const activeConversation = ref(1)
const newMessage = ref('')
const messagesList = ref(null)

// 模拟会话数据
const conversations = ref([
  {
    id: 1,
    username: '张三',
    avatar: '',
    lastMessage: '你好，请问这个相机还可以租吗？',
    time: '2分钟前',
    unread: 2
  },
  {
    id: 2,
    username: '李四',
    avatar: '',
    lastMessage: '谢谢，物品已收到',
    time: '1小时前',
    unread: 0
  },
  {
    id: 3,
    username: '系统消息',
    avatar: '',
    lastMessage: '您的订单已完成',
    time: '昨天',
    unread: 1
  }
])

// 模拟消息数据
const messages = ref({
  1: [
    {
      id: 1,
      content: '你好，请问这个相机还可以租吗？',
      time: '14:30',
      isSelf: false,
      username: '张三'
    },
    {
      id: 2,
      content: '您好，可以的，请问您需要租多久？',
      time: '14:32',
      isSelf: true
    },
    {
      id: 3,
      content: '大概需要一周时间，周末拍婚礼用',
      time: '14:35',
      isSelf: false,
      username: '张三'
    }
  ],
  2: [
    {
      id: 4,
      content: '物品已收到，谢谢！',
      time: '13:20',
      isSelf: false,
      username: '李四'
    },
    {
      id: 5,
      content: '不客气，使用过程中有问题随时联系',
      time: '13:22',
      isSelf: true
    }
  ]
})

// 计算属性
const currentConversation = computed(() => {
  return conversations.value.find(c => c.id === activeConversation.value)
})

const currentMessages = computed(() => {
  return messages.value[activeConversation.value] || []
})

// 方法
const selectConversation = (id) => {
  activeConversation.value = id
  // 标记为已读
  const conversation = conversations.value.find(c => c.id === id)
  if (conversation) {
    conversation.unread = 0
  }
  
  // 滚动到底部
  nextTick(() => {
    scrollToBottom()
  })
}

const sendMessage = () => {
  if (!newMessage.value.trim()) return
  
  const message = {
    id: Date.now(),
    content: newMessage.value,
    time: new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }),
    isSelf: true
  }
  
  if (!messages.value[activeConversation.value]) {
    messages.value[activeConversation.value] = []
  }
  
  messages.value[activeConversation.value].push(message)
  
  // 更新会话列表的最后消息
  const conversation = conversations.value.find(c => c.id === activeConversation.value)
  if (conversation) {
    conversation.lastMessage = newMessage.value
    conversation.time = '刚刚'
  }
  
  newMessage.value = ''
  
  nextTick(() => {
    scrollToBottom()
  })
}

const scrollToBottom = () => {
  if (messagesList.value) {
    messagesList.value.scrollTop = messagesList.value.scrollHeight
  }
}

const startNewConversation = () => {
  ElMessage.info('新建对话功能开发中')
}
</script>

<style scoped>
.messages-page {
  padding: 20px;
  height: calc(100vh - 120px);
}

.page-header h1 {
  margin: 0 0 8px 0;
  color: #303133;
}

.page-header p {
  margin: 0 0 24px 0;
  color: #909399;
}

.messages-container {
  display: grid;
  grid-template-columns: 300px 1fr;
  gap: 20px;
  height: calc(100% - 80px);
}

/* 会话列表 */
.conversations-list {
  background: white;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.list-header {
  padding: 16px;
  border-bottom: 1px solid #f0f0f0;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.list-header h3 {
  margin: 0;
  color: #303133;
}

.conversation-items {
  height: calc(100% - 60px);
  overflow-y: auto;
}

.conversation-item {
  display: flex;
  align-items: center;
  padding: 12px 16px;
  cursor: pointer;
  border-bottom: 1px solid #f8f8f8;
  transition: background-color 0.2s;
}

.conversation-item:hover {
  background-color: #f8f9fa;
}

.conversation-item.active {
  background-color: #ecf5ff;
}

.conversation-info {
  flex: 1;
  margin-left: 12px;
  min-width: 0;
}

.username {
  font-weight: 600;
  color: #303133;
  margin-bottom: 4px;
}

.last-message {
  color: #909399;
  font-size: 12px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.time {
  color: #c0c4cc;
  font-size: 11px;
  margin-top: 2px;
}

/* 消息内容区 */
.messages-content {
  background: white;
  border-radius: 8px;
  display: flex;
  flex-direction: column;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.no-conversation {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100%;
}

.chat-area {
  display: flex;
  flex-direction: column;
  height: 100%;
}

.chat-header {
  padding: 16px;
  border-bottom: 1px solid #f0f0f0;
  display: flex;
  align-items: center;
}

.chat-username {
  margin-left: 12px;
  font-weight: 600;
  color: #303133;
}

.messages-list {
  flex: 1;
  padding: 16px;
  overflow-y: auto;
}

.message-item {
  display: flex;
  margin-bottom: 16px;
  align-items: flex-start;
}

.message-item.self {
  justify-content: flex-end;
}

.message-content {
  max-width: 60%;
  margin: 0 8px;
}

.message-text {
  background: #f0f0f0;
  padding: 8px 12px;
  border-radius: 12px;
  word-wrap: break-word;
}

.message-item.self .message-text {
  background: #409eff;
  color: white;
}

.message-time {
  font-size: 11px;
  color: #c0c4cc;
  margin-top: 4px;
  text-align: center;
}

.message-input {
  padding: 16px;
  border-top: 1px solid #f0f0f0;
  display: flex;
  gap: 12px;
}

.message-input .el-textarea {
  flex: 1;
}

@media (max-width: 768px) {
  .messages-container {
    grid-template-columns: 1fr;
  }
  
  .conversations-list {
    display: none;
  }
}
</style>