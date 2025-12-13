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
        // 创建新对象以触发Vue响应式更新
        this.userInfo = { ...this.userInfo, coin: newCoin }
        console.log('💰 用户余额已更新:', newCoin)
      }
    }
  },

  persist: {
    key: 'smartshare-user',
    storage: localStorage,
    paths: ['userInfo', 'token', 'isLoggedIn']
  }
})