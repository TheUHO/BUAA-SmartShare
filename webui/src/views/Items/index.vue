<template>
  <div class="items-page">
    <!-- 搜索和筛选区域 -->
    <div class="search-filter-section">
      <div class="search-box">
        <el-input
          v-model="searchParams.keyword"
          placeholder="搜索物品名称、描述..."
          class="search-input"
          clearable
          @keydown.enter="handleSearch"
        >
          <template #append>
            <el-button @click="handleSearch" type="primary">
              <el-icon><Search /></el-icon>
            </el-button>
          </template>
        </el-input>
      </div>
      
      <div class="filter-controls">
        <!-- 分类筛选 -->
        <el-select
          v-model="searchParams.category"
          placeholder="选择分类"
          clearable
          @change="handleSearch"
          style="width: 150px"
        >
          <el-option
            v-for="category in categories"
            :key="category.cid"
            :label="category.cname"
            :value="category.cid"
          />
        </el-select>
        
        <!-- 价格区间 -->
        <el-select
          v-model="searchParams.priceRange"
          placeholder="价格区间"
          clearable
          @change="handleSearch"
          style="width: 150px"
        >
          <el-option label="0-10元/天" value="0-10" />
          <el-option label="10-30元/天" value="10-30" />
          <el-option label="30-50元/天" value="30-50" />
          <el-option label="50元以上/天" value="50+" />
        </el-select>
        
        <!-- 排序方式 -->
        <el-select
          v-model="searchParams.sort"
          placeholder="排序方式"
          @change="handleSearch"
          style="width: 150px"
        >
          <el-option label="最新发布" value="created_at" />
          <el-option label="价格从低到高" value="price_asc" />
          <el-option label="价格从高到低" value="price_desc" />
          <el-option label="热门程度" value="popularity" />
          <el-option label="评分最高" value="rating" />
        </el-select>
        
        <!-- 状态筛选 -->
        <el-select
          v-model="searchParams.status"
          placeholder="物品状态"
          clearable
          @change="handleSearch"
          style="width: 120px"
        >
          <el-option label="可租赁" value="available" />
          <el-option label="已租出" value="rented" />
        </el-select>
      </div>
    </div>

    <!-- 结果统计和视图切换 -->
    <div class="result-header">
      <div class="result-info">
        <span>共找到 <strong>{{ pagination.total }}</strong> 件物品</span>
        <el-tag v-if="searchParams.keyword" type="info" closable @close="clearKeyword">
          关键词: {{ searchParams.keyword }}
        </el-tag>
        <el-tag v-if="selectedCategory" type="success" closable @close="clearCategory">
          分类: {{ selectedCategory.cname }}
        </el-tag>
      </div>
      
      <div class="view-controls">
        <el-radio-group v-model="viewMode" @change="handleViewModeChange">
          <el-radio-button value="grid">
            <el-icon><Grid /></el-icon>
          </el-radio-button>
          <el-radio-button value="list">
            <el-icon><List /></el-icon>
          </el-radio-button>
        </el-radio-group>
      </div>
    </div>

    <!-- 物品列表 -->
    <div v-loading="loading" class="items-container">
      <!-- 网格视图 -->
      <div v-if="viewMode === 'grid'" class="items-grid">
        <div 
          v-for="item in items" 
          :key="item.iid"
          class="item-card"
          @click="goToItemDetail(item.iid)"
        >
          <div class="item-image">
            <img :src="item.images?.[0] || '/placeholder-image.jpg'" :alt="item.iname" />
            <div class="item-status" :class="item.status">
              {{ item.status === 'available' ? '可租赁' : '已租出' }}
            </div>
            <div v-if="item.is_featured" class="featured-badge">推荐</div>
          </div>
          
          <div class="item-info">
            <h4 class="item-title">{{ item.iname }}</h4>
            <p class="item-desc">{{ item.description }}</p>
            
            <div class="item-details">
              <div class="item-price">
                <span class="price">¥{{ item.rent_price }}</span>
                <span class="unit">/天</span>
              </div>
              
              <div class="item-meta">
                <span class="rating" v-if="item.rating && typeof item.rating === 'number'">
                  <el-icon><Star /></el-icon>
                  {{ item.rating.toFixed(1) }}
                </span>
                <span class="location">
                  <el-icon><LocationInformation /></el-icon>
                  {{ item.location || '校内' }}
                </span>
              </div>
            </div>
            
            <div class="item-stats">
              <span><el-icon><View /></el-icon> {{ item.view_count }}</span>
              <span><el-icon><ShoppingCart /></el-icon> {{ item.rent_count }}</span>
              <span class="owner">{{ item.owner_name }}</span>
            </div>
            
            <div class="item-actions">
              <el-button 
                type="primary" 
                size="small" 
                @click.stop="rentItem(item)"
                :disabled="item.status !== 'available'"
              >
                {{ item.status === 'available' ? '立即租赁' : '已租出' }}
              </el-button>
              <el-button
                type="default"
                size="small"
                @click.stop="contactOwner(item)"
                style="margin-left:8px"
              >
                联系出租方
              </el-button>
            </div>
          </div>
        </div>
      </div>
      
      <!-- 列表视图 -->
      <div v-else class="items-list">
        <div 
          v-for="item in items" 
          :key="item.iid"
          class="item-row"
          @click="goToItemDetail(item.iid)"
        >
          <div class="row-image">
            <img :src="item.images?.[0] || '/placeholder-image.jpg'" :alt="item.iname" />
          </div>
          
          <div class="row-content">
            <div class="row-header">
              <h4 class="item-title">{{ item.iname }}</h4>
              <div class="item-status" :class="item.status">
                {{ item.status === 'available' ? '可租赁' : '已租出' }}
              </div>
            </div>
            
            <p class="item-desc">{{ item.description }}</p>
            
            <div class="row-meta">
              <span class="category">{{ getCategoryName(item.category_id) }}</span>
              <span class="location">
                <el-icon><LocationInformation /></el-icon>
                {{ item.location || '校内' }}
              </span>
              <span class="owner">发布者: {{ item.owner_name }}</span>
            </div>
            
            <div class="row-footer">
              <div class="price-info">
                <span class="price">¥{{ item.rent_price }}/天</span>
                <span v-if="item.rating" class="rating">
                  <el-icon><Star /></el-icon>
                  {{ item.rating.toFixed(1) }}
                </span>
              </div>
              
              <div class="row-actions">
                <el-button 
                  type="primary" 
                  size="small" 
                  @click.stop="rentItem(item)"
                  :disabled="item.status !== 'available'"
                >
                  {{ item.status === 'available' ? '立即租赁' : '已租出' }}
                </el-button>
                <el-button
                  type="default"
                  size="small"
                  @click.stop="contactOwner(item)"
                  style="margin-left:8px"
                >
                  联系出租方
                </el-button>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      <!-- 空状态 -->
      <div v-if="!loading && items.length === 0" class="empty-state">
        <el-empty description="没有找到符合条件的物品">
          <el-button type="primary" @click="clearFilters">清空筛选条件</el-button>
        </el-empty>
      </div>
    </div>

    <!-- 分页 -->
    <!-- 联系出租方对话框 -->
    <el-dialog
      v-model="showContactDialog"
      :title="contactTarget ? `联系 ${contactTarget.owner_name || '发布者'}` : '联系出租方'"
      width="520px"
      destroy-on-close
    >
    <div style="margin-bottom: 12px; color: #606266;">针对物品：<strong>{{ (contactTarget && contactTarget.iname) || '' }}</strong></div>
      <el-input
        type="textarea"
        v-model="contactMessage"
        placeholder="请输入要发送的消息，例如：我想在 XX 日期租用，联系方式是..."
        :rows="6"
      />

      <template #footer>
        <el-button @click="showContactDialog = false">取消</el-button>
        <el-button type="primary" @click="sendMessage" :loading="sendingMessage">发送消息</el-button>
      </template>
    </el-dialog>

    <div v-if="pagination.total > 0" class="pagination-wrapper">
      <el-pagination
        :current-page="pagination.current"
        :page-size="pagination.pageSize"
        :total="pagination.total"
        :page-sizes="[12, 24, 48]"
        layout="total, sizes, prev, pager, next, jumper"
        @current-change="handlePageChange"
        @size-change="handlePageSizeChange"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { 
  Search, Grid, List, Star, LocationInformation, View, ShoppingCart
} from '@element-plus/icons-vue'
import { useAppStore } from '@/store/app'
import { useUserStore } from '@/store/user'
import { itemApi, categoryApi } from '@/api'

const router = useRouter()
const route = useRoute()
const appStore = useAppStore()
const userStore = useUserStore()

// 响应式数据
const loading = ref(false)
const items = ref([])
const categories = ref([])
const viewMode = ref('grid')

// 搜索参数
const searchParams = ref({
  keyword: '',
  category: null,
  priceRange: null,
  sort: 'created_at',
  status: null,
  page: 1,
  pageSize: 12
})

// 分页信息
const pagination = ref({
  current: 1,
  pageSize: 12,
  total: 0
})

// 计算属性
const selectedCategory = computed(() => {
  if (!searchParams.value.category) return null
  return categories.value.find(cat => cat.cid === searchParams.value.category)
})

// 方法
const getCategoryName = (categoryId) => {
  const category = categories.value.find(cat => cat.cid === categoryId)
  return category ? category.cname : '未知分类'
}

const handleSearch = async () => {
  pagination.value.current = 1
  await loadItems()
}

const handlePageChange = (page) => {
  pagination.value.current = page
  loadItems()
}

const handlePageSizeChange = (size) => {
  pagination.value.pageSize = size
  pagination.value.current = 1
  loadItems()
}

const handleViewModeChange = () => {
  // 可以保存用户偏好到本地存储
  localStorage.setItem('itemsViewMode', viewMode.value)
}

const clearKeyword = () => {
  searchParams.value.keyword = ''
  handleSearch()
}

const clearCategory = () => {
  searchParams.value.category = null
  handleSearch()
}

const clearFilters = () => {
  searchParams.value = {
    keyword: '',
    category: null,
    priceRange: null,
    sort: 'created_at',
    status: null,
    page: 1,
    pageSize: 12
  }
  handleSearch()
}

const goToItemDetail = (itemId) => {
  router.push(`/items/${itemId}`)
}

const rentItem = async (item) => {
  if (!userStore.isLoggedIn) {
    ElMessageBox.confirm('请先登录后再进行租赁操作', '提示', {
      confirmButtonText: '去登录',
      cancelButtonText: '取消',
      type: 'warning'
    }).then(() => {
      router.push('/login')
    }).catch(() => {})
    return
  }
  
  if (item.status !== 'available') {
    ElMessage.warning('该物品暂不可租赁')
    return
  }
  
  // 跳转到物品详情页进行租赁
  router.push(`/items/${item.iid}`)
}

// 联系出租方（弹出对话框并发送消息）
const showContactDialog = ref(false)
const contactTarget = ref(null)
const contactMessage = ref('')
const sendingMessage = ref(false)

const contactOwner = (item) => {
  // 需要登录
  if (!userStore.isLoggedIn) {
    ElMessageBox.confirm('请先登录后再联系出租方', '提示', {
      confirmButtonText: '去登录',
      cancelButtonText: '取消',
      type: 'warning'
    }).then(() => {
      router.push('/login')
    }).catch(() => {})
    return
  }

  contactTarget.value = item
  contactMessage.value = `你好，我对《${item.iname}》感兴趣，请问还可租赁吗？` // 简短模板
  showContactDialog.value = true
}

const sendMessage = async () => {
  if (!contactTarget.value) return
  const content = (contactMessage.value || '').trim()
  if (!content) {
    ElMessage.warning('请输入消息内容')
    return
  }

  sendingMessage.value = true
  try {
    // 尝试调用后端消息发送接口（如果后端未实现则会报错）
    const payload = {
      to_uid: contactTarget.value.owner_uid || contactTarget.value.owner_id,
      item_id: contactTarget.value.iid,
      content
    }

    try {
      const res = await fetch('/api/messages/send/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          ...(userStore.token ? { 'Authorization': `Bearer ${userStore.token}` } : {})
        },
        body: JSON.stringify(payload)
      })

      if (res.ok) {
        ElMessage.success('消息已发送，等待对方回复')
        showContactDialog.value = false
        contactMessage.value = ''
        return
      }
    } catch (e) {
      console.warn('发送消息到后端失败，使用本地mock存储', e)
    }

    // 后端不可用 -> 本地mock：保存到 localStorage
    const key = 'mock_messages'
    const existing = JSON.parse(localStorage.getItem(key) || '[]')
    existing.push({
      id: Date.now(),
      from_uid: userStore.userInfo?.uid || null,
      to_uid: payload.to_uid,
      item_id: payload.item_id,
      content: payload.content || content,
      created_at: new Date().toISOString(),
      status: 'sent_local'
    })
    localStorage.setItem(key, JSON.stringify(existing))
    ElMessage.success('消息已保存（本地模拟），后端未启用消息功能')
    showContactDialog.value = false
    contactMessage.value = ''
  } finally {
    sendingMessage.value = false
  }
}

const loadItems = async () => {
  loading.value = true
  try {
    // 获取所有物品数据
    const response = await itemApi.getItems({})
    console.log('物品API响应:', response)
    
    // 处理API响应数据格式
    let allItems = []
    if (response && response.data) {
      // 映射字段名以匹配前端期望的格式
      allItems = (response.data || []).map(item => ({
        ...item,
        iname: item.title,           // 标题映射
        rent_price: item.daily_rent, // 租金映射
        images: item.image_urls,     // 图片数组映射
        category_id: item.cid        // 分类ID映射
      }))
    } else {
      allItems = response.items || []
    }
    
    // 应用筛选条件
    let filteredItems = allItems
    
    // 关键词搜索
    if (searchParams.value.keyword) {
      const keyword = searchParams.value.keyword.toLowerCase()
      filteredItems = filteredItems.filter(item => 
        item.iname.toLowerCase().includes(keyword) ||
        item.description?.toLowerCase().includes(keyword)
      )
    }
    
    // 分类筛选
    if (searchParams.value.category) {
      filteredItems = filteredItems.filter(item => 
        item.category_id === searchParams.value.category
      )
    }
    
    // 状态筛选
    if (searchParams.value.status) {
      filteredItems = filteredItems.filter(item => 
        item.status === searchParams.value.status
      )
    }
    
    // 价格范围筛选
    if (searchParams.value.priceRange) {
      const pr = String(searchParams.value.priceRange || '')
      let min = 0
      let max = Infinity
      if (pr.includes('+')) {
        // e.g. "50+"
        min = parseFloat(pr.replace('+', '')) || 0
        max = Infinity
      } else if (pr.includes('-')) {
        const parts = pr.split('-').map(p => parseFloat(p))
        min = Number.isFinite(parts[0]) ? parts[0] : 0
        max = Number.isFinite(parts[1]) ? parts[1] : Infinity
      } else {
        const p = parseFloat(pr)
        if (Number.isFinite(p)) {
          min = p
          max = p
        }
      }

      filteredItems = filteredItems.filter(item => {
        const price = parseFloat(item.rent_price) || 0
        return price >= min && price <= max
      })
    }
    
    // 排序
    if (searchParams.value.sort) {
      filteredItems.sort((a, b) => {
        switch (searchParams.value.sort) {
          case 'price_asc':
            return parseFloat(a.rent_price) - parseFloat(b.rent_price)
          case 'price_desc':
            return parseFloat(b.rent_price) - parseFloat(a.rent_price)
          case 'popularity':
            return (b.view_count || 0) - (a.view_count || 0)
          case 'latest':
          case 'created_at':
          default:
            return new Date(b.created_at) - new Date(a.created_at)
        }
      })
    }
    
    // 前端实现分页逻辑
    const startIndex = (pagination.value.current - 1) * pagination.value.pageSize
    const endIndex = startIndex + pagination.value.pageSize
    items.value = filteredItems.slice(startIndex, endIndex)
    pagination.value.total = filteredItems.length
    
    console.log(`筛选结果: 原始${allItems.length}条 -> 筛选后${filteredItems.length}条 -> 当前页显示${items.value.length}条`)
    
  } catch (error) {
    console.error('加载物品列表失败:', error)
    ElMessage.error('加载失败，请稍后重试')
    
    // 设置测试数据
    items.value = Array.from({ length: 12 }, (_, i) => ({
      iid: i + 1,
      iname: `测试物品 ${i + 1}`,
      description: '这是一个测试物品的描述信息，用于展示物品的基本信息和特性',
      rent_price: Math.floor(Math.random() * 50) + 10,
      status: Math.random() > 0.3 ? 'available' : 'rented',
      view_count: Math.floor(Math.random() * 100),
      rent_count: Math.floor(Math.random() * 20),
      rating: (Math.random() * 2 + 3).toFixed(1),
      location: '学院路校区',
      owner_name: `用户${i + 1}`,
      category_id: Math.floor(Math.random() * 6) + 1,
      images: [],
      is_featured: Math.random() > 0.8
    }))
    pagination.value.total = 48
    
  } finally {
    loading.value = false
  }
}

const loadCategories = async () => {
  try {
    const response = await categoryApi.getCategories()
    console.log('物品页面分类API响应:', response)
    
    if (response && response.data && response.status === 'success') {
      categories.value = response.data
      console.log('✅ 物品页面分类加载成功:', categories.value.length, '个分类')
    } else {
      throw new Error('分类API响应格式错误')
    }
  } catch (error) {
    console.error('❌ 加载分类失败:', error)
    // 使用默认分类
    categories.value = [
      { cid: 1, cname: '数码产品' },
      { cid: 2, cname: '生活电器' },
      { cid: 3, cname: '运动器材' },
      { cid: 4, cname: '学习用品' },
      { cid: 5, cname: '交通工具' },
      { cid: 6, cname: '其他' }
    ]
    console.log('使用默认分类数据')
  }
}

// 监听路由参数变化
watch(() => route.query, (newQuery) => {
  if (newQuery.category) {
    searchParams.value.category = parseInt(newQuery.category)
  }
  if (newQuery.keyword) {
    searchParams.value.keyword = newQuery.keyword
  }
  if (newQuery.sort) {
    searchParams.value.sort = newQuery.sort
  }
}, { immediate: true })

onMounted(async () => {
  // 恢复用户视图偏好
  const savedViewMode = localStorage.getItem('itemsViewMode')
  if (savedViewMode) {
    viewMode.value = savedViewMode
  }
  
  await loadCategories()
  await loadItems()
})
</script>

<style scoped>
.items-page {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

/* 搜索筛选区域 */
.search-filter-section {
  background: white;
  padding: 24px;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
  margin-bottom: 24px;
}

.search-box {
  margin-bottom: 16px;
}

.search-input {
  max-width: 600px;
}

.filter-controls {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
  align-items: center;
}

/* 结果头部 */
.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding: 0 4px;
}

.result-info {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}

.view-controls {
  display: flex;
  align-items: center;
}

/* 物品容器 */
.items-container {
  min-height: 400px;
}

/* 网格视图 */
.items-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 20px;
}

.item-card {
  background: white;
  border-radius: 12px;
  overflow: hidden;
  cursor: pointer;
  transition: all 0.3s ease;
  border: 1px solid #f0f0f0;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
}

.item-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
}

.item-image {
  position: relative;
  width: 100%;
  height: 200px;
  overflow: hidden;
  background: #f5f7fa;
}

.item-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.3s ease;
}

.item-card:hover .item-image img {
  transform: scale(1.05);
}

.item-status {
  position: absolute;
  top: 8px;
  right: 8px;
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 500;
}

.item-status.available {
  background: #67c23a;
  color: white;
}

.item-status.rented {
  background: #f56c6c;
  color: white;
}

.featured-badge {
  position: absolute;
  top: 8px;
  left: 8px;
  background: linear-gradient(135deg, #ff9a56 0%, #ff6b95 100%);
  color: white;
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 500;
}

.item-info {
  padding: 16px;
}

.item-title {
  font-size: 16px;
  font-weight: 600;
  margin-bottom: 8px;
  color: #303133;
  overflow: hidden;
  display: -webkit-box;
  -webkit-line-clamp: 1;
  line-clamp: 1;
  -webkit-box-orient: vertical;
}

.item-desc {
  font-size: 14px;
  color: #909399;
  margin-bottom: 12px;
  overflow: hidden;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  -webkit-box-orient: vertical;
  line-height: 1.4;
}

.item-details {
  margin-bottom: 12px;
}

.item-price {
  margin-bottom: 8px;
}

.item-price .price {
  font-size: 18px;
  color: #f56c6c;
  font-weight: bold;
}

.item-price .unit {
  font-size: 14px;
  color: #909399;
}

.item-meta {
  display: flex;
  gap: 12px;
  font-size: 12px;
  color: #909399;
}

.item-meta span {
  display: flex;
  align-items: center;
  gap: 4px;
}

.rating {
  color: #f7ba2a;
}

.item-stats {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
  font-size: 12px;
  color: #909399;
}

.item-stats span {
  display: flex;
  align-items: center;
  gap: 4px;
}

.owner {
  font-weight: 500;
  color: #606266;
}

.item-actions {
  display: flex;
  gap: 8px;
}

.item-actions .el-button {
  flex: 1;
}

/* 列表视图 */
.items-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.item-row {
  background: white;
  border-radius: 12px;
  padding: 20px;
  cursor: pointer;
  transition: all 0.3s ease;
  border: 1px solid #f0f0f0;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
  display: flex;
  gap: 20px;
}

.item-row:hover {
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.08);
}

.row-image {
  width: 120px;
  height: 90px;
  border-radius: 8px;
  overflow: hidden;
  background: #f5f7fa;
  flex-shrink: 0;
}

.row-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.row-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.row-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
}

.row-meta {
  display: flex;
  gap: 16px;
  font-size: 14px;
  color: #909399;
}

.row-meta span {
  display: flex;
  align-items: center;
  gap: 4px;
}

.category {
  background: #f0f2f5;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 12px;
}

.row-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: auto;
}

.price-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.price-info .price {
  font-size: 18px;
  color: #f56c6c;
  font-weight: bold;
}

.row-actions {
  display: flex;
  gap: 8px;
}

/* 空状态 */
.empty-state {
  text-align: center;
  padding: 60px 20px;
}

/* 分页 */
.pagination-wrapper {
  display: flex;
  justify-content: center;
  margin-top: 40px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .items-page {
    padding: 16px;
  }
  
  .search-filter-section {
    padding: 16px;
  }
  
  .filter-controls {
    gap: 8px;
  }
  
  .filter-controls .el-select {
    width: 120px !important;
  }
  
  .result-header {
    flex-direction: column;
    gap: 12px;
    align-items: flex-start;
  }
  
  .items-grid {
    grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
    gap: 16px;
  }
  
  .item-row {
    flex-direction: column;
    gap: 12px;
  }
  
  .row-image {
    width: 100%;
    height: 160px;
  }
  
  .row-header {
    flex-direction: column;
    gap: 8px;
    align-items: flex-start;
  }
  
  .row-meta {
    flex-wrap: wrap;
    gap: 8px;
  }
  
  .row-footer {
    flex-direction: column;
    gap: 12px;
    align-items: flex-start;
  }
}
</style>