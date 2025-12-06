/**
 * WebSocket 连接管理服务
 * 用于实时消息推送
 */

import { useUserStore } from '@/store/user'
import { ElMessage } from 'element-plus'

class WebSocketService {
  constructor() {
    this.ws = null
    this.url = null
    this.messageHandlers = {}
    this.reconnectAttempts = 0
    this.maxReconnectAttempts = 5
    this.reconnectDelay = 3000
    this.heartbeatInterval = null
  }

  /**
   * 连接到WebSocket服务器
   */
  connect(userId) {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      console.warn('WebSocket already connected')
      return
    }

    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const host = window.location.host
    this.url = `${protocol}//${host}/ws/messages/${userId}/`

    try {
      this.ws = new WebSocket(this.url)

      this.ws.onopen = () => {
        console.log('WebSocket connected')
        this.reconnectAttempts = 0
        this.startHeartbeat()
        this.emit('connected')
      }

      this.ws.onmessage = (event) => {
        this.handleMessage(event.data)
      }

      this.ws.onerror = (error) => {
        console.error('WebSocket error:', error)
        this.emit('error', error)
      }

      this.ws.onclose = () => {
        console.log('WebSocket disconnected')
        this.stopHeartbeat()
        this.emit('disconnected')
        this.attemptReconnect(userId)
      }
    } catch (error) {
      console.error('Failed to connect WebSocket:', error)
      this.attemptReconnect(userId)
    }
  }

  /**
   * 尝试重新连接
   */
  attemptReconnect(userId) {
    if (this.reconnectAttempts < this.maxReconnectAttempts) {
      this.reconnectAttempts++
      console.log(
        `Attempting to reconnect (${this.reconnectAttempts}/${this.maxReconnectAttempts})...`
      )
      setTimeout(() => {
        this.connect(userId)
      }, this.reconnectDelay)
    } else {
      console.error('Max reconnect attempts reached')
      ElMessage.error('WebSocket 连接失败，请刷新页面')
    }
  }

  /**
   * 处理收到的消息
   */
  handleMessage(data) {
    try {
      const message = JSON.parse(data)
      console.log('Received message:', message)

      const type = message.type
      if (this.messageHandlers[type]) {
        this.messageHandlers[type].forEach((callback) => {
          callback(message)
        })
      }

      // 全局消息处理
      this.emit('message', message)
    } catch (error) {
      console.error('Failed to parse message:', error)
    }
  }

  /**
   * 注册消息处理器
   */
  on(type, callback) {
    if (!this.messageHandlers[type]) {
      this.messageHandlers[type] = []
    }
    this.messageHandlers[type].push(callback)
  }

  /**
   * 移除消息处理器
   */
  off(type, callback) {
    if (this.messageHandlers[type]) {
      const index = this.messageHandlers[type].indexOf(callback)
      if (index > -1) {
        this.messageHandlers[type].splice(index, 1)
      }
    }
  }

  /**
   * 全局事件触发
   */
  emit(event, data) {
    if (this.messageHandlers[event]) {
      this.messageHandlers[event].forEach((callback) => {
        callback(data)
      })
    }
  }

  /**
   * 发送消息
   */
  send(data) {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(data))
    } else {
      console.error('WebSocket is not connected')
      throw new Error('WebSocket 连接未建立')
    }
  }

  /**
   * 发送消息到用户
   */
  sendMessage(recipientUid, content) {
    this.send({
      type: 'send_message',
      recipient_uid: recipientUid,
      content: content
    })
  }

  /**
   * 标记消息已读
   */
  markAsRead(midList) {
    this.send({
      type: 'mark_as_read',
      mid_list: midList
    })
  }

  /**
   * 发送心跳包保持连接活跃
   */
  startHeartbeat() {
    this.heartbeatInterval = setInterval(() => {
      if (this.ws && this.ws.readyState === WebSocket.OPEN) {
        this.send({ type: 'ping' })
      }
    }, 30000) // 每30秒发送一次心跳
  }

  /**
   * 停止心跳
   */
  stopHeartbeat() {
    if (this.heartbeatInterval) {
      clearInterval(this.heartbeatInterval)
      this.heartbeatInterval = null
    }
  }

  /**
   * 断开连接
   */
  disconnect() {
    this.stopHeartbeat()
    if (this.ws) {
      this.ws.close()
      this.ws = null
    }
  }

  /**
   * 获取连接状态
   */
  isConnected() {
    return this.ws && this.ws.readyState === WebSocket.OPEN
  }
}

// 导出单例
export default new WebSocketService()
