import request from '@/utils/request'

// 用户相关 API
export const userApi = {
  // 获取用户列表
  getUsers(params = {}) {
    return request({
      url: '/users/',
      method: 'get',
      params
    })
  },

  // 获取用户详情
  getUserById(uid) {
    return request({
      url: `/users/${uid}/`,
      method: 'get'
    })
  },

  // 注册功能（如果后端支持）
  register(data) {
    return request({
      url: '/users/',
      method: 'post',
      data
    })
  },

  // 更新用户信息
  updateUser(uid, data) {
    return request({
      url: `/users/${uid}/update/`,
      method: 'put',
      data
    })
  },

  // 用户登录
  login(data) {
    return request({
      url: '/test/login/',  // 使用后端的测试登录API
      method: 'post',
      data
    })
  },

  // 获取用户信用分数
  getCreditScore(uid) {
    return request({
      url: `/users/${uid}/credit/`,
      method: 'get'
    })
  }
}

// 物品相关 API
export const itemApi = {
  // 获取物品列表
  getItems(params = {}) {
    return request({
      url: '/items/',  // 使用真实的物品API
      method: 'get',
      params
    })
  },

  // 获取物品统计信息（mock实现，后端可对接 /items/stats/）
  getStats() {
    // mock: 返回Promise，实际应为API请求
    return Promise.resolve({
      items: 100,
      users: 50,
      orders: 200
    })
    // 若后端已实现：
    // return request({ url: '/items/stats/', method: 'get' })
  },

  // 获取物品详情
  getItemById(iid) {
    return request({
      url: `/items/${iid}/`,
      method: 'get'
    })
  },

  // 发布物品（创建物品）
  createItem(data) {
    return request({
      url: '/items/create/',
      method: 'post',
      data
    })
  },

  // 更新物品
  updateItem(iid, data) {
    return request({
      url: `/items/${iid}/update/`,
      method: 'put',
      data
    })
  },

  // 删除物品
  deleteItem(iid) {
    return request({
      url: `/items/${iid}/delete/`,
      method: 'delete'
    })
  },

  // 根据分类获取物品
  getItemsByCategory(cid, params = {}) {
    return request({
      url: `/items/category/${cid}/`,
      method: 'get',
      params
    })
  },

  // 根据用户获取物品
  getItemsByUser(uid, params = {}) {
    return request({
      url: `/items/owner/${uid}/`,
      method: 'get',
      params
    })
  }
}

// 分类相关 API
export const categoryApi = {
  // 获取分类列表
  getCategories(params = {}) {
    return request({
      url: '/test/categories/',  // 使用测试API
      method: 'get',
      params
    })
  },

  // 获取分类详情
  getCategoryById(cid) {
    return request({
      url: `/categories/${cid}/`,
      method: 'get'
    })
  }
}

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

  // 获取未读消息数量
  getUnreadCount(user_uid) {
    return request({
      url: '/test/messages/unread-count/',
      method: 'get',
      params: { user_uid }
    })
  },

  // 标记消息为已读
  markAsRead(mid) {
    return request({
      url: '/test/messages/mark-read/',
      method: 'post',
      data: { mid }
    })
  }
}

// 评价相关 API
export const reviewApi = {
  // 获取评价列表
  getReviews(params = {}) {
    return request({
      url: '/reviews/',
      method: 'get',
      params
    })
  },

  // 创建评价
  createReview(data) {
    return request({
      url: '/reviews/',
      method: 'post',
      data
    })
  },

  // 获取订单评价
  getOrderReview(oid) {
    return request({
      url: `/reviews/order/${oid}/`,
      method: 'get'
    })
  },

  // 获取用户评价统计
  getUserRatingStats(uid) {
    return request({
      url: `/reviews/user/${uid}/statistics/`,
      method: 'get'
    })
  }
}

// 订单相关API
export const orderApi = {
  // 获取订单列表
  getOrders(params = {}) {
    return request({
      url: '/orders/',
      method: 'get',
      params
    })
  },

  // 获取订单详情
  getOrderById(oid) {
    return request({
      url: `/orders/${oid}/`,
      method: 'get'
    })
  },

  // 创建订单
  createOrder(data) {
    return request({
      url: '/orders/create/',
      method: 'post',
      data
    })
  },

  // 获取用户订单
  getUserOrders(uid, params = {}) {
    return request({
      url: `/orders/user/${uid}/`,
      method: 'get',
      params
    })
  },

  // 确认订单
  confirmOrder(oid) {
    return request({
      url: `/orders/${oid}/status/`,
      method: 'post',
      data: { action: 'confirm' }
    })
  },

  // 开始租用
  startRental(oid) {
    return request({
      url: `/orders/${oid}/status/`,
      method: 'post',
      data: { action: 'start' }
    })
  },

  // 完成归还
  completeReturn(oid, data = {}) {
    return request({
      url: `/orders/${oid}/status/`,
      method: 'post',
      data: { 
        action: 'complete',
        penalty_amount: data.penalty_amount || 0
      }
    })
  },

  // 取消订单
  cancelOrder(oid, reason = '') {
    return request({
      url: `/orders/${oid}/status/`,
      method: 'post',
      data: { 
        action: 'cancel',
        reason 
      }
    })
  },

  // 更新订单状态 - 通用方法
  updateOrderStatus(oid, data) {
    return request({
      url: `/orders/${oid}/status/`,
      method: 'post',
      data
    })
  }
}

// 文件上传相关API
export const uploadApi = {
  // 上传图片
  uploadImage(file, onProgress) {
    const formData = new FormData()
    formData.append('image', file)
    
    return request({
      url: '/upload/image/',
      method: 'post',
      data: formData,
      headers: {
        'Content-Type': 'multipart/form-data'
      },
      onUploadProgress: onProgress,
      // 自定义响应处理，因为上传API的响应格式不同
      transformResponse: [function (data) {
        try {
          const parsed = JSON.parse(data)
          // 如果是成功响应，包装成标准格式
          if (parsed.status === 'success') {
            return {
              status: 'success',
              data: parsed.data,
              ...parsed.data // 同时在顶层也包含url等字段以保持兼容性
            }
          }
          return parsed
        } catch (error) {
          return data
        }
      }]
    })
  }
}