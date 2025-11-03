import { defineStore } from 'pinia'

export const useAppStore = defineStore('app', {
  state: () => ({
    loading: false,
    sidebarCollapsed: false,
    categories: [],
    searchKeyword: '',
    searchFilters: {
      category: null,
      campus: null,
      priceRange: [0, 1000],
      sortBy: 'created_at'
    }
  }),

  getters: {
    isLoading: (state) => state.loading,
    menuCollapsed: (state) => state.sidebarCollapsed,
    allCategories: (state) => state.categories,
    currentFilters: (state) => state.searchFilters
  },

  actions: {
    // 设置加载状态
    setLoading(loading) {
      this.loading = loading
    },

    // 切换侧边栏
    toggleSidebar() {
      this.sidebarCollapsed = !this.sidebarCollapsed
    },

    // 设置分类列表
    setCategories(categories) {
      this.categories = categories
    },

    // 获取分类列表
    async fetchCategories() {
      try {
        const response = await fetch('/api/categories/')
        const data = await response.json()
        
        if (data.status === 'success') {
          this.setCategories(data.data)
        }
      } catch (error) {
        console.error('获取分类失败:', error)
      }
    },

    // 加载分类列表（别名方法）
    async loadCategories() {
      return this.fetchCategories()
    },

    // 设置搜索关键词
    setSearchKeyword(keyword) {
      this.searchKeyword = keyword
    },

    // 更新搜索筛选条件
    updateSearchFilters(filters) {
      this.searchFilters = { ...this.searchFilters, ...filters }
    },

    // 重置筛选条件
    resetSearchFilters() {
      this.searchFilters = {
        category: null,
        campus: null,
        priceRange: [0, 1000],
        sortBy: 'created_at'
      }
      this.searchKeyword = ''
    }
  },

  persist: {
    key: 'smartshare-app',
    storage: localStorage,
    paths: ['sidebarCollapsed', 'searchFilters']
  }
})