import { defineStore } from 'pinia'
import { categoryApi } from '../api'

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
      console.log('从API获取分类列表...')
      this.loading = true
      
      try {
        const response = await categoryApi.getCategories()
        console.log('分类API响应:', response)
        
        if (response && response.data && response.status === 'success') {
          // 修复：API返回的数据在 response.data 中，而不是 response.data.data
          const categories = response.data.map(cat => ({
            id: cat.cid,       // 映射 cid 到 id
            cid: cat.cid,      // 保留原始 cid
            cname: cat.cname,  // 保留分类名称
            name: cat.cname,   // 映射到 name 字段以兼容旧代码
            description: cat.description
          }))
          this.setCategories(categories)
          console.log('✅ 分类列表加载成功:', categories.length, '个分类')
        } else {
          throw new Error('API响应格式错误')
        }
      } catch (error) {
        console.error('获取分类失败:', error)
        // 使用备用数据
        const fallbackCategories = [
          { id: 1, name: '数码产品', description: '电脑、手机、相机等数码设备' },
          { id: 2, name: '生活电器', description: '厨房电器、清洁设备等' },
          { id: 3, name: '运动器材', description: '健身器材、户外用品等' },
          { id: 4, name: '图书文具', description: '书籍、文具用品等' },
          { id: 5, name: '服装配饰', description: '衣服、鞋帽、配饰等' },
          { id: 6, name: '其他', description: '其他类别物品' }
        ]
        this.setCategories(fallbackCategories)
        console.log('使用备用分类数据:', fallbackCategories)
      } finally {
        this.loading = false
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