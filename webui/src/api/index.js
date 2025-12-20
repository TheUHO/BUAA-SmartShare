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
      url: `/users/${uid}`,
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

  // 删除用户（管理员功能）
  deleteUser(uid) {
    return request({
      url: `/users/${uid}/delete/`,
      method: 'delete'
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
  },

  // 修改密码
  changePassword(uid, data) {
    return request({
      url: `/users/${uid}/change-password/`,
      method: 'post',
      data
    })
  },

  // 更新隐私设置
  updatePrivacy(uid, data) {
    return request({
      url: `/users/${uid}/privacy/`,
      method: 'post',
      data
    })
  },

  // 获取最近消息
  getRecentMessages(uid) {
    return request({
      url: '/messages/recent/',
      method: 'get',
      params: { uid }
    }).catch(error => {
      console.warn('getRecentMessages API unavailable, returning empty:', error)
      return { status: 'success', data: [] }
    })
  },

  // 获取交易记录
  getTransactions(uid) {
    // 后端可能未实现 /transactions/，使用可降级策略返回空数组以避免前端抛错
    return request({
      url: '/transactions/',
      method: 'get',
      params: { uid }
    }).catch(error => {
      console.warn('getTransactions API unavailable, returning empty:', error)
      return { status: 'success', data: [] }
    })
  }

  // 从 orders 派生的交易流水（后端 credits.views.list_transactions 映射到 /api/transactions/transactions/）
  ,getTransactionsFromOrders(uid, params = {}) {
    return request({
      url: '/transactions/transactions/',
      method: 'get',
      params: { uid, ...params }
    }).catch(error => {
      console.warn('getTransactionsFromOrders API unavailable, returning empty:', error)
      return { status: 'success', data: [], summary: {}, count: 0 }
    })
  }

  // 获取用户信用记录（credits.get_user_credit_logs 映射到 /api/transactions/user/:uid/ ）
  ,getCreditLogs(uid, params = {}) {
    return request({
      url: `/transactions/user/${uid}/`,
      method: 'get',
      params: { ...params }
    }).catch(error => {
      console.warn('getCreditLogs API unavailable, returning empty:', error)
      return { status: 'success', data: [], count: 0 }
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

  // 获取物品统计信息
  // 后端实现：GET /api/statistics/
  getStats() {
    return request({
      url: '/api/statistics/',
      method: 'get'
    }).catch(error => {
      console.warn('统计数据API不可用，返回空数据:', error)
      return {
        status: 'success',
        data: {
          items: 0,
          users: 0,
          orders: 0
        }
      }
    })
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
  },

  // 获取收藏列表
  getFavorites(uid, params = {}) {
    return request({
      url: '/items/favorites/',
      method: 'get',
      params: { uid, ...params }
    })
  },

  // 添加收藏
  addFavorite(iid, uid) {
    return request({
      url: `/items/favorites/${iid}/add/`,
      method: 'post',
      data: { uid }
    })
  },

  // 移除收藏
  removeFavorite(iid, uid) {
    return request({
      url: `/items/favorites/${iid}/remove/`,
      method: 'delete',
      data: { uid }
    })
  },

  // 检查是否已收藏
  checkFavorite(iid, uid) {
    return request({
      url: `/items/favorites/${iid}/check/`,
      method: 'get',
      params: { uid }
    })
  }
}

// 分类相关 API
export const categoryApi = {
  // 获取分类列表
  getCategories(params = {}) {
    return request({
      url: '/categories/',  // 使用真实API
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
  // 获取当前用户的所有对话列表
  getConversations(user_uid, params = {}) {
    return request({
      url: `/messages/conversations/`,
      method: 'get',
      params: { user_uid, ...params }
    })
  },

  // 发送消息
  sendMessage(data) {
    return request({
      url: '/messages/send/',
      method: 'post',
      data
    })
  },

  // 获取对话历史
  getConversation(user1_uid, user2_uid, params = {}) {
    return request({
      url: `/messages/conversation/`,
      method: 'get',
      params: { user1_uid, user2_uid, ...params }
    })
  },

  // 获取未读消息数量
  getUnreadCount(user_uid) {
    return request({
      url: `/messages/unread-count/`,
      method: 'get',
      params: { user_uid }
    })
  },

  // 标记消息为已读
  markAsRead(sender_uid, receiver_uid) {
    return request({
      url: `/messages/mark-read/`,
      method: 'post',
      data: { sender_uid, receiver_uid }
    })
  },

  // 将当前用户收到的所有消息标为已读
  markAllRead(receiver_uid) {
    return request({
      url: `/messages/mark-all-read/`,
      method: 'post',
      data: { receiver_uid }
    }).catch(error => {
      console.warn('markAllRead failed:', error)
      return { status: 'error' }
    })
  },

  // 发送物品咨询消息
  sendItemInquiry(data) {
    return request({
      url: '/messages/inquiry/',
      method: 'post',
      data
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
      url: '/reviews/create/',
      method: 'post',
      data
    })
  },

  // 根据订单ID获取评价
  getReviewByOrder(oid) {
    return request({
      url: `/reviews/order/${oid}/`,
      method: 'get'
    })
  },

  // 获取用户评价列表
  getUserReviews(uid, params = {}) {
    return request({
      url: `/reviews/user/${uid}/`,
      method: 'get',
      params
    })
  },

  // 获取物品评价列表
  getItemReviews(item_id, params = {}) {
    return request({
      url: `/reviews/item/${item_id}/`,
      method: 'get',
      params
    }).catch(error => {
      // 如果后端返回 404（暂无评论），前端不应将其视为错误，返回空数组以便页面正常显示
      if (error && error.response && error.response.status === 404) {
        return { status: 'success', data: [] }
      }
      return Promise.reject(error)
    })
  },

  // 获取用户评分统计
  getUserRatingStats(uid) {
    return request({
      url: `/reviews/user/${uid}/statistics/`,
      method: 'get'
    })
  },

  // 获取物品评分统计
  getItemRatingStats(item_id) {
    return request({
      url: `/reviews/item/${item_id}/statistics/`,
      method: 'get'
    })
  },

  // 检查是否可以评价订单
  checkCanReview(oid, reviewer_uid) {
    return request({
      url: `/reviews/check/${oid}/`,
      method: 'get',
      params: { reviewer_uid }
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
  },

  // 支付订单
  payOrder(oid, paymentData = {}) {
    return request({
      url: `/orders/${oid}/pay/`,
      method: 'post',
      data: paymentData
    })
  },

  // 获取支付信息
  getPaymentInfo(oid) {
    return request({
      url: `/orders/${oid}/payment-info/`,
      method: 'get'
    })
  },

  // 退款操作
  refundOrder(oid, reason = '') {
    return request({
      url: `/orders/${oid}/refund/`,
      method: 'post',
      data: { reason }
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

// 仲裁相关 API
export const arbitrationApi = {
  // 创建仲裁申请
  createArbitration(data) {
    return request({
      url: '/arbitrations/create/',
      method: 'post',
      data
    })
  },

  // 获取仲裁详情
  getArbitrationById(aid) {
    return request({
      url: `/arbitrations/${aid}/`,
      method: 'get'
    })
  },

  // 获取仲裁列表
  getArbitrations(params = {}) {
    return request({
      url: '/arbitrations/',
      method: 'get',
      params
    })
  },

  // 获取用户相关的仲裁
  getUserArbitrations(userUid, params = {}) {
    return request({
      url: '/arbitrations/',
      method: 'get',
      params: {
        user_uid: userUid,
        ...params
      }
    })
  },

  // 解决仲裁（管理员功能）
  resolveArbitration(aid, data) {
    return request({
      url: `/arbitrations/${aid}/resolve/`,
      method: 'post',
      data
    })
  },

  // 分配仲裁给管理员（管理员功能）
  assignArbitration(aid, adminUid) {
    return request({
      url: `/arbitrations/${aid}/assign/`,
      method: 'post',
      data: {
        admin_uid: adminUid
      }
    })
  }
}