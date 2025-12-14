import { defineStore } from 'pinia'

export const useUserStore = defineStore('user', {
  state: () => ({
    userInfo: null,
    token: null,
    isLoggedIn: false
  }),

  getters: {
    userId: (state) => state.userInfo?.uid,
    username: (state) => state.userInfo?.username,
    email: (state) => state.userInfo?.email,
    role: (state) => state.userInfo?.role,
    creditScore: (state) => state.userInfo?.credit_score,
    coin: (state) => state.userInfo?.coin
  },

  actions: {
    // 设置用户信息
    setUserInfo(userInfo) {
      this.userInfo = userInfo
      this.isLoggedIn = true
    },

    // 设置token
    setToken(token) {
      this.token = token
    },

    // 快速登录设置（用于开发阶段）
    quickLogin(userInfo, token) {
      this.setUserInfo(userInfo)
      this.setToken(token)
    },

    // 登录
    async login(credentials) {
      try {
        // 这里调用登录API
        const response = await fetch('/api/users/login/', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify(credentials)
        })

        const data = await response.json()

        if (data.status === 'success') {
          this.setToken(data.token)
          this.setUserInfo(data.user)
          return { success: true }
        } else {
          return { success: false, message: data.message }
        }
      } catch (error) {
        return { success: false, message: '登录失败，请稍后重试' }
      }
    },

    // 登出
    logout() {
      this.userInfo = null
      this.token = null
      this.isLoggedIn = false
    },

    // 更新用户信息
    updateUserInfo(updates) {
      if (this.userInfo) {
        this.userInfo = { ...this.userInfo, ...updates }
      }
    },

    // 更新用户货币余额
    updateUserCoin(newCoin) {
      if (this.userInfo) {
        this.userInfo.coin = newCoin
      }
    },

    // 从后端刷新完整的用户信息，保持前端状态与后端同步
    async refreshUserInfo() {
      if (!this.userInfo?.uid || !this.isLoggedIn) {
        console.warn('[userStore] 无法刷新: 用户未登录或uid缺失')
        return false
      }

      try {
        console.log(`[userStore] 开始刷新用户信息 (uid: ${this.userInfo.uid})...`)

        // 动态导入 API，避免循环依赖
        const { userApi } = await import('@/api')
        const response = await userApi.getUserById(this.userInfo.uid)

        console.log('[userStore] API原始响应:', response)

        // 处理两种可能的响应格式
        let userData = null

        if (response && response.status === 'success' && response.data) {
          // 新格式：{status: 'success', data: {...}}
          userData = response.data
        } else if (response && response.uid) {
          // 兼容旧格式：直接返回用户对象
          userData = response
        }

        if (userData) {
          const oldCoin = this.userInfo.coin
          const oldCreditScore = this.userInfo.credit_score

          this.setUserInfo(userData)

          console.log(`[userStore] 用户信息已刷新:`)
          console.log(`  - 硬币: ${oldCoin} → ${userData.coin}`)
          console.log(`  - 信用分: ${oldCreditScore} → ${userData.credit_score}`)

          return true
        }

        console.warn('[userStore] API返回了意外的响应格式:', response)
        return false
      } catch (error) {
        console.error('[userStore] 刷新用户信息失败:', error)
        console.error('[userStore] 错误堆栈:', error.stack)
        return false
      }
    }
  },

  persist: {
    key: 'smartshare-user',
    storage: localStorage,
    paths: ['userInfo', 'token', 'isLoggedIn']
  }
})