import request from '@/utils/request'

// 消息相关 API
export const messageApi = {
  // 发送消息
  sendMessage(data) {
    return request({
      url: '/test/messages/send/',
      method: 'post',
      data
    })
  },

  // 获取对话历史
  getConversation(user1_uid, user2_uid, params = {}) {
    return request({
      url: '/test/messages/conversation/',
      method: 'get',
      params: {
        user1_uid,
        user2_uid,
        ...params
      }
    })
  },

  // 获取用户对话列表
  getConversationList(user_uid, params = {}) {
    return request({
      url: '/test/messages/conversations/',
      method: 'get',
      params: {
        user_uid,
        ...params
      }
    })
  },

  // 获取未读消息数量
  getUnreadCount(user_uid) {
    return request({
      url: '/test/messages/unread-count/',
      method: 'get',
      params: { user_uid }
    })
  },

  // 标记对话为已读
  markAsRead(receiver_uid, sender_uid) {
    return request({
      url: '/test/messages/mark-read/',
      method: 'post',
      data: {
        receiver_uid,
        sender_uid
      }
    })
  },

  // 发送系统通知（仅管理员）
  sendSystemNotification(data) {
    return request({
      url: '/messages/system/send/',
      method: 'post',
      data
    })
  },

  // 获取系统通知列表
  getSystemNotifications(user_uid, params = {}) {
    return request({
      url: '/messages/system/list/',
      method: 'get',
      params: {
        user_uid,
        ...params
      }
    })
  },

  // 获取所有系统通知（管理员）
  getAllSystemNotifications(params = {}) {
    return request({
      url: '/messages/system/admin/list/',
      method: 'get',
      params
    })
  }
}