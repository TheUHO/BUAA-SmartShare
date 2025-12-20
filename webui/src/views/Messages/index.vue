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
          <!-- 统一使用用户头像 -->
          <el-avatar
            :size="40"
            :src="conversation.avatar"
            :icon="User"
          />
          <div class="conversation-info">
            <div class="user-name">{{ conversation.otherUserName }}</div>
            <div class="last-message">{{ formatLastMessage(conversation.lastMessage) }}</div>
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
              <!-- 系统通知 / 卡片 / 普通消息 -->
            <div
              v-for="message in messages"
              :key="message.mid"
              class="message-item"
              :class="{
                'own-message': message.sender_uid === currentUserId,
                'system-notification': isSystemNotification(message)
              }"
            >
              <!-- 系统通知特殊渲染 -->
              <template v-if="isSystemNotification(message)">
                <div
                  class="system-notification-content"
                  :class="`notification-type-${getNotificationData(message).notification_type || 'system'}`"
                >
                  <div class="notification-header">
                    <el-icon class="notification-icon">
                      <component :is="getNotificationIcon(getNotificationData(message).notification_type || 'system')" />
                    </el-icon>
                    <span class="notification-type">{{ getNotificationTypeText(getNotificationData(message).notification_type || 'system') }}</span>
                    <el-tag
                      :type="getNotificationPriorityType(getNotificationData(message).priority)"
                      size="small"
                      class="priority-tag"
                    >
                      {{ getNotificationPriorityText(getNotificationData(message).priority) }}
                    </el-tag>
                  </div>
                  <h4 class="notification-title">{{ getNotificationData(message).title }}</h4>
                  <div class="notification-body" v-html="(getNotificationData(message).content || '').replace(/\n/g, '<br>')"></div>
                  <div class="notification-footer">
                    <span class="notification-time">{{ formatTime(message.created_at) }}</span>
                    <span class="notification-source">来自系统管理员</span>
                  </div>
                </div>
              </template>

              <!-- 卡片消息 -->
              <template v-else-if="isCardMessage(message)">
                <div class="card-message-content">
                  <el-card class="card-message" shadow="hover" @click="() => handleCardClick(message)">
                    <div class="card-badge" :class="getCardData(message).card_type === 'item' ? 'badge-item' : 'badge-order'">{{ getCardData(message).card_type === 'item' ? '物品' : '订单' }}</div>
                    <div style="display:flex;gap:12px;align-items:center">
                      <div style="width:120px;flex-shrink:0">
                        <img :src="getCardData(message).data.image || (getCardData(message).data.image_urls && getCardData(message).data.image_urls[0]) || ''" style="width:120px;height:90px;object-fit:cover;border-radius:6px" />
                      </div>
                      <div style="flex:1">
                        <div style="display:flex;align-items:center;gap:8px"><div style="font-weight:600;font-size:15px">{{ getCardData(message).data.title }}</div></div>
                        <div style="color:#666;margin-top:6px;line-height:1.3">{{ getCardData(message).data.description }}</div>
                        <div style="margin-top:8px;color:#909399;font-size:12px">
                          <template v-if="getCardData(message).card_type === 'item'">
                            日租: ¥{{ getCardData(message).data.daily_rent || '-' }}
                          </template>
                          <template v-else>
                            状态: {{ getCardData(message).data.status || '-' }}<br />
                            押金: ¥{{ getCardData(message).data.deposit || '-' }}&nbsp; 租金: ¥{{ getCardData(message).data.daily_rent || '-' }}&nbsp; 总计: ¥{{ getCardData(message).data.total_rent || '-' }}
                          </template>
                        </div>
                      </div>
                      <div style="flex-shrink:0">
                        <!-- 可扩展：在客户端直接提供操作按钮 -->
                      </div>
                    </div>
                    <div style="margin-top:8px;text-align:right;color:#c0c4cc;font-size:12px">{{ formatTime(message.created_at) }}</div>
                  </el-card>
                </div>
              </template>

              <!-- 普通消息 -->
              <template v-else>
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
              </template>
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

              <!-- 当输入为空时显示“+”按钮，点击弹出快速发送弹窗 -->
              <el-button
                v-if="!newMessage.trim()"
                circle
                @click="openQuickSendDialog"
                class="quick-send-button"
                title="发送我的足迹/订单"
              >
                <el-icon><Plus /></el-icon>
              </el-button>

              <!-- 普通发送按钮 -->
              <el-button
                v-else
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

      <!-- 快速发送弹窗 -->
      <el-dialog v-model="showQuickSendDialog" title="快速发送" width="70%" :close-on-click-modal="false">
        <div v-loading="loadingQuickList">
          <el-tabs v-model="activeQuickTab">
            <el-tab-pane label="最近浏览的物品" name="items">
              <el-row :gutter="20">
                <el-col v-for="item in recentItems" :key="item.iid" :span="6" style="margin-bottom: 20px;">
                  <el-card :body-style="{ padding: '8px' }">
                    <div style="height:110px;overflow:hidden;display:flex;align-items:center;justify-content:center">
                      <img :src="item.image_urls?.[0] || item.image_url || ''" style="width:100%;height:100%;object-fit:cover" />
                    </div>
                    <div style="margin-top:8px">
                      <div style="font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">{{ item.title }}</div>
                      <div style="color:#888;font-size:12px;height:34px;overflow:hidden;text-overflow:ellipsis">{{ item.description }}</div>
                      <div style="margin-top:6px;display:flex;justify-content:space-between;align-items:center">
                        <div style="font-size:13px">日租: ¥{{ item.daily_rent || '-' }}</div>
                        <el-button type="primary" size="mini" @click="sendCardMessage('item', item)">发送</el-button>
                      </div>
                    </div>
                  </el-card>
                </el-col>
              </el-row>
              <div v-if="recentItems.length === 0" class="empty-state"><el-empty description="暂无物品" /></div>
            </el-tab-pane>

            <el-tab-pane label="相关订单" name="orders">
              <el-row :gutter="20">
                <el-col v-for="o in relatedOrders" :key="o.oid" :span="12" style="margin-bottom: 16px;">
                  <el-card>
                    <div style="display:flex;justify-content:space-between;align-items:center">
                      <div>
                        <div style="font-weight:600">订单 {{ o.oid }}</div>
                        <div style="color:#888;font-size:12px">物品: {{ o.item_title || o.item_name || '-' }}</div>
                        <div style="color:#888;font-size:12px">租期: {{ o.start_time || '-' }} - {{ o.end_time || '-' }}</div>
                      </div>
                      <el-button type="primary" size="mini" @click="sendCardMessage('order', o)">发送</el-button>
                    </div>
                  </el-card>
                </el-col>
              </el-row>
              <div v-if="relatedOrders.length === 0" class="empty-state"><el-empty description="暂无相关订单" /></div>
            </el-tab-pane>
          </el-tabs>
        </div>
        <template #footer>
          <el-button @click="showQuickSendDialog = false">取消</el-button>
        </template>
      </el-dialog>

    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, computed, nextTick, watch } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Refresh, User, Bell, Warning, InfoFilled, Tools, Lock, Plus, SuccessFilled, Document, Opportunity, ShoppingBag } from '@element-plus/icons-vue'
import { useUserStore } from '@/store/user'
import { messageApi, itemApi, orderApi } from '@/api/index'
import websocketService from '@/utils/websocket'
import { renderMarkdown } from '@/utils/markdown'
import { useRouter } from 'vue-router'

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
const router = useRouter()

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
      // 补全每条卡片消息的图片/数据
      for (const m of messages.value) {
        enrichCardData(m)
      }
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
    // 将对话移动到顶部并更新最后消息预览
    moveConversationToTop(selectedConversation.value.otherUserId, messageContent, newMessageItem.created_at)
  } catch (error) {
    console.error('发送消息失败:', error)
    ElMessage.error('发送消息失败')
  } finally {
    sending.value = false
  }
}

// 快速发送弹窗相关
const showQuickSendDialog = ref(false)
const activeQuickTab = ref('items')
const recentItems = ref([])
const relatedOrders = ref([])
const loadingQuickList = ref(false)

const openQuickSendDialog = async () => {
  if (!selectedConversation.value || !currentUserId.value) return
  showQuickSendDialog.value = true
  loadingQuickList.value = true
  try {
    // 获取对方的物品（作为展示）
    const itemsResp = await itemApi.getItemsByUser(selectedConversation.value.otherUserId)
    recentItems.value = (itemsResp && itemsResp.data) ? itemsResp.data.slice(0, 8) : []

    // 获取当前用户的订单并筛选出与对方相关的订单（双方参与）
    const ordersResp = await orderApi.getUserOrders(currentUserId.value, { role: 'all' })
    let myOrders = (ordersResp && ordersResp.data) ? ordersResp.data : []
    relatedOrders.value = myOrders.filter(o => (o.renter_uid === selectedConversation.value.otherUserId || o.owner_uid === selectedConversation.value.otherUserId)).slice(0, 8)
  } catch (e) {
    console.error('加载快速发送列表失败:', e)
    recentItems.value = []
    relatedOrders.value = []
  } finally {
    loadingQuickList.value = false
  }
}

const sendCardMessage = async (type, payload) => {
  if (!selectedConversation.value) return
  // 构建 Markdown 卡片内容：图片 + 标题 + 简短信息 + 链接（如果有）
  let md = ''
  // 构建结构化卡片对象并发送（服务端也可识别并持久化）
  const card = { type: 'card', card_type: type, data: {} }
  if (type === 'item') {
    const item = payload
    card.data = {
      iid: item.iid,
      title: item.title,
      description: item.description,
      image_urls: item.image_urls || (item.image_url ? [item.image_url] : []),
      image: (item.image_urls && item.image_urls[0]) || item.image_url || '',
      daily_rent: item.daily_rent
    }
  } else if (type === 'order') {
    const o = payload
    // 如果有 iid，尝试拉取物品详情以获取图片与 owner
    let itemData = null
    if (o.iid) {
      try {
        const itemResp = await itemApi.getItemById(o.iid)
        if (itemResp && itemResp.status === 'success' && itemResp.data) itemData = itemResp.data
      } catch (e) {
        console.warn('获取订单关联物品失败', e)
      }
    }

    card.data = {
      oid: o.oid,
      iid: o.iid || (itemData && itemData.iid),
      title: o.item_title || o.item_name || (itemData && itemData.title) || `订单 ${o.oid}`,
      description: itemData?.description || o.remark || '',
      image_urls: itemData?.image_urls || (itemData?.image_url ? [itemData.image_url] : []),
      image: (itemData?.image_urls && itemData.image_urls[0]) || itemData?.image_url || '',
      owner_uid: itemData?.owner_uid || o.owner_uid || null,
      renter_uid: o.renter_uid || null,
      start_time: o.start_time,
      end_time: o.end_time,
      deposit: o.deposit,
      daily_rent: o.daily_rent,
      total_rent: o.total_rent,
      status: o.status
    }
  }

  try {
    const response = await messageApi.sendMessage({
      sender_uid: currentUserId.value,
      receiver_uid: selectedConversation.value.otherUserId,
      content: JSON.stringify(card)
    })

    if (response && response.status === 'success') {
      ElMessage.success('已发送卡片')
    } else {
      ElMessage.error('发送失败')
    }

    // 本地添加并刷新（content 使用结构化 JSON 字符串）
    const now = new Date().toISOString()
    messages.value.push({
      mid: Date.now(),
      sender_uid: currentUserId.value,
      receiver_uid: selectedConversation.value.otherUserId,
      content: JSON.stringify(card),
      created_at: now,
      is_read: true
    })
    // 把对话移动到顶部并用卡片标题作预览
    const preview = type === 'item' ? `【卡片】${card.data.title}` : `【卡片】订单 ${card.data.oid}`
    moveConversationToTop(selectedConversation.value.otherUserId, preview, now)

    showQuickSendDialog.value = false
    await nextTick()
    scrollToBottom()
  } catch (e) {
    console.error('发送卡片消息失败:', e)
    ElMessage.error('发送卡片消息失败')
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
      conversations.value = rawConversations.map(c => {
        // 检查是否是系统通知（发送者为管理员且消息是系统通知格式）
        return {
          otherUserId: c.other_user_uid,
          otherUserName: c.other_username,
          avatar: c.other_avatar_url || `https://api.dicebear.com/7.x/avataaars/svg?seed=${c.other_user_name}`,
          lastMessage: c.last_message,
          lastMessageTime: c.last_message_time,
          unreadCount: c.unread_count,
          isSystemNotification: checkIfSystemNotification(c.last_message)
        }
      })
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
        // 若为卡片消息且缺少图片，尝试补全
        enrichCardData(msg)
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

// 补全卡片数据
const enrichCardData = async (msg) => {
  if (!msg || !isCardMessage(msg)) return
  try {
    const card = getCardData(msg)
    if (!card) return
    const iid = card.data?.iid
    if (iid && !(card.data.image || (card.data.image_urls && card.data.image_urls.length))) {
      const resp = await itemApi.getItemById(iid)
      if (resp && resp.status === 'success' && resp.data) {
        const item = resp.data
        card.data.image_urls = item.image_urls || (item.image_url ? [item.image_url] : [])
        card.data.image = (card.data.image_urls && card.data.image_urls[0]) || item.image_url || ''
        card.data.title = card.data.title || item.title
        card.data.description = card.data.description || item.description
        card.data.owner_uid = card.data.owner_uid || item.owner_uid
        // 更新消息内容为新的 JSON 字符串（保持后端原始格式）
        msg.content = JSON.stringify(card)
      }
    }
  } catch (e) {
    console.warn('enrichCardData failed', e)
  }
}

// 判断是否为卡片消息
const isCardMessage = (message) => {
  try {
    const content = typeof message.content === 'string' ? JSON.parse(message.content) : message.content
    return content && content.type === 'card'
  } catch {
    return false
  }
}

// 解析卡片消息数据
const getCardData = (message) => {
  try {
    const content = typeof message.content === 'string' ? JSON.parse(message.content) : message.content
    return content && content.type === 'card' ? content : {}
  } catch {
    return {}
  }
}

// 将对话移动到列表顶部
const moveConversationToTop = (otherUserId, lastMessage, lastMessageTime) => {
  const idx = conversations.value.findIndex(c => c.otherUserId === otherUserId)
  if (idx !== -1) {
    const conv = conversations.value.splice(idx, 1)[0]
    conv.lastMessage = lastMessage || conv.lastMessage
    conv.lastMessageTime = lastMessageTime || new Date().toISOString()
    conversations.value.unshift(conv)
  }
}

// 点击卡片跳转（物品或订单）
const handleCardClick = (message) => {
  const card = getCardData(message)
  if (!card || !card.card_type) return
  if (card.card_type === 'item' && card.data && card.data.iid) {
    router.push({ path: `/items/${card.data.iid}` })
  } else if (card.card_type === 'order' && card.data && card.data.oid) {
    router.push({ path: `/orders/${card.data.oid}` })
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

// 判断是否是系统通知
const isSystemNotification = (message) => {
  // 检查消息是否为系统通知类型
  if (message.message_type === 'notification' ||
      message.message_type === 'arbitration' ||
      message.message_type === 'order') {
    return true
  }

  // 检查消息内容是否是JSON格式并且包含通知类型
  try {
    const content = JSON.parse(message.content)
    return content.type === 'system_notification' ||
           content.type === 'arbitration_notification' ||
           content.type === 'order_notification'
  } catch {
    return false
  }
}

// 获取系统通知的解析数据
const getNotificationData = (message) => {
  try {
    const content = JSON.parse(message.content)
    if (content.type === 'system_notification' ||
        content.type === 'arbitration_notification' ||
        content.type === 'order_notification') {
      return content
    }
    return {}
  } catch {
    return {}
  }
}

// 格式化对话列表中显示的最后一条消息
const formatLastMessage = (message) => {
  if (!message) return '暂无消息'

  // 检查是否是系统通知
  try {
    const parsed = JSON.parse(message)
    if (parsed.type === 'system_notification') {
      // 如果是系统通知，显示标题
      return `[系统通知] ${parsed.title || '系统公告'}`
    }
    if (parsed.type === 'arbitration_notification') {
      // 仲裁通知
      const typeText = parsed.notification_type === 'arbitration_initiated' ? '仲裁申请' : '仲裁结果'
      return `[${typeText}] ${parsed.title || '仲裁通知'}`
    }
    if (parsed.type === 'order_notification') {
      // 订单通知
      return `[订单申请] ${parsed.title || '订单通知'}`
    }
    if (parsed.type === 'card') {
      // card 类型，显示简短预览
      const title = parsed.data?.title || parsed.data?.item_title || (parsed.data?.oid ? ('订单 ' + parsed.data.oid) : '')
      return `[卡片] ${title || '卡片消息'}`
    }
  } catch {
    // 解析失败，显示原始消息
  }

  // 普通消息，截取前50个字符
  return message.length > 50 ? message.substring(0, 50) + '...' : message
}

// 检查消息是否是系统通知（用于对话列表）
const checkIfSystemNotification = (message) => {
  if (!message) return false

  try {
    const parsed = JSON.parse(message)
    return parsed.type === 'system_notification'
  } catch {
    return false
  }
}

// 获取通知类型文本
const getNotificationTypeText = (type) => {
  const typeMap = {
    'system': '系统公告',
    'activity': '活动通知',
    'maintenance': '维护通知',
    'security': '安全提醒',
    'arbitration_initiated': '仲裁申请',
    'arbitration_resolved': '仲裁结果',
    'order_request': '订单申请',
    'arbitration': '仲裁通知',
    'order': '订单通知'
  }
  return typeMap[type] || '系统公告'
}

// 获取通知类型图标
const getNotificationIcon = (type) => {
  const iconMap = {
    'system': InfoFilled,
    'activity': Bell,
    'maintenance': Tools,
    'security': Lock,
    'arbitration_initiated': Warning,
    'arbitration_resolved': SuccessFilled,
    'order_request': Document,
    'arbitration': Opportunity,
    'order': ShoppingBag
  }
  return iconMap[type] || Bell
}

// 获取通知优先级类型（用于el-tag）
const getNotificationPriorityType = (priority) => {
  const priorityMap = {
    'low': 'info',
    'normal': 'primary',
    'high': 'danger'
  }
  return priorityMap[priority] || 'primary'
}

// 获取通知优先级文本
const getNotificationPriorityText = (priority) => {
  const priorityMap = {
    'low': '低',
    'normal': '普通',
    'high': '高'
  }
  return priorityMap[priority] || '普通'
}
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

.message-item.system-notification {
  justify-content: center;
  margin: 24px 0;
}

/* 系统通知特殊样式 */
.system-notification-content {
  background: linear-gradient(135deg, #f5f7fa 0%, #e3f2fd 100%);
  border: 1px solid #e1f5fe;
  border-radius: 12px;
  padding: 16px 20px;
  width: 600px; /* 固定宽度 */
  max-width: 90vw; /* 在小屏幕上响应式 */
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  position: relative;
}

/* 卡片消息居中显示 */
.card-message-content {
  width: 100%;
  display: flex;
  justify-content: center;
  margin: 0 auto;
}
.card-message {
  width: 600px;
  max-width: 90vw;
  border-radius: 12px;
  padding: 12px;
  background: #fff;
  border: 1px solid #eef6ff;
  box-shadow: 0 2px 8px rgba(0,0,0,0.06);
}

.card-message { position: relative; }
.card-badge {
  position: absolute;
  top: 8px;
  right: 14px;
  padding: 4px 8px;
  border-radius: 12px;
  font-size: 12px;
  color: white;
  z-index: 5;
}
.card-message { padding-top: 20px; }
.card-badge.badge-item { background: #409eff; }
.card-badge.badge-order { background: #67c23a; }

.system-notification-content::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 4px;
  background: linear-gradient(90deg, #409eff 0%, #67c23a 50%, #e6a23c 100%);
  border-radius: 12px 12px 0 0;
}

.notification-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
}

.notification-icon {
  color: #409eff;
  font-size: 18px;
}

.notification-type {
  font-size: 14px;
  font-weight: 500;
  color: #303133;
}

.priority-tag {
  margin-left: auto;
}

.notification-title {
  margin: 0 0 8px 0;
  font-size: 16px;
  font-weight: 600;
  color: #1a237e;
  line-height: 1.4;
}

.notification-body {
  color: #424242;
  line-height: 1.6;
  margin-bottom: 12px;
  font-size: 14px;
  white-space: pre-wrap; /* 支持换行 */
  word-wrap: break-word; /* 长单词换行 */
}

.notification-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 12px;
  color: #757575;
  border-top: 1px solid rgba(0, 0, 0, 0.06);
  padding-top: 8px;
}

/* 不同类型通知的特殊样式 - 增强视觉效果 */
.system-notification-content.notification-type-system {
  border-left: 4px solid #409eff !important;
  background: linear-gradient(135deg, #f0f9ff 0%, #e6f7ff 100%) !important;
  box-shadow: 0 2px 8px rgba(64, 158, 255, 0.2) !important;
}

.system-notification-content.notification-type-system::before {
  background: linear-gradient(90deg, #409eff 0%, #1890ff 100%) !important;
}

.system-notification-content.notification-type-activity {
  border-left: 4px solid #67c23a !important;
  background: linear-gradient(135deg, #f6ffed 0%, #e8f5e8 100%) !important;
  box-shadow: 0 2px 8px rgba(103, 194, 58, 0.2) !important;
}

.system-notification-content.notification-type-activity::before {
  background: linear-gradient(90deg, #67c23a 0%, #52c41a 100%) !important;
}

.system-notification-content.notification-type-maintenance {
  border-left: 4px solid #e6a23c !important;
  background: linear-gradient(135deg, #fffaf0 0%, #fff7e6 100%) !important;
  box-shadow: 0 2px 8px rgba(230, 162, 60, 0.2) !important;
}

.system-notification-content.notification-type-maintenance::before {
  background: linear-gradient(90deg, #e6a23c 0%, #faad14 100%) !important;
}

.system-notification-content.notification-type-security {
  border-left: 4px solid #f56c6c !important;
  background: linear-gradient(135deg, #fff2f0 0%, #ffebee 100%) !important;
  box-shadow: 0 2px 8px rgba(245, 108, 108, 0.2) !important;
}

.system-notification-content.notification-type-security::before {
  background: linear-gradient(90deg, #f56c6c 0%, #ff4d4f 100%) !important;
}

/* 不同类型通知的图标颜色 - 增强效果 */
.notification-type-system .notification-icon {
  color: #409eff !important;
  font-size: 20px !important;
}

.notification-type-activity .notification-icon {
  color: #67c23a !important;
  font-size: 20px !important;
}

.notification-type-maintenance .notification-icon {
  color: #e6a23c !important;
  font-size: 20px !important;
}

.notification-type-security .notification-icon {
  color: #f56c6c !important;
  font-size: 20px !important;
}

/* 通知类型的文字样式增强 */
.notification-type-system .notification-type {
  color: #1890ff !important;
  font-weight: 600 !important;
}

.notification-type-activity .notification-type {
  color: #52c41a !important;
  font-weight: 600 !important;
}

.notification-type-maintenance .notification-type {
  color: #faad14 !important;
  font-weight: 600 !important;
}

.notification-type-security .notification-type {
  color: #ff4d4f !important;
  font-weight: 600 !important;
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
  height: 32px;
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

  .system-notification-content {
    width: 95%;
    padding: 12px 16px;
  }

  .notification-title {
    font-size: 15px;
  }

  .notification-body {
    font-size: 13px;
  }
}
</style>
