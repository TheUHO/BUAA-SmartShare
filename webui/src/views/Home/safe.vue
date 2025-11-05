<template>
  <div class="home-page">
    <!-- 轮播横幅 -->
    <div class="banner-section">
      <el-carousel height="300px" indicator-position="outside">
        <el-carousel-item v-for="banner in banners" :key="banner.id">
          <div class="banner-content" :style="{ background: banner.gradient }">
            <h3>{{ banner.title }}</h3>
            <p>{{ banner.description }}</p>
            <el-button type="primary" size="large">
              {{ banner.buttonText }}
              <el-icon><ArrowRight /></el-icon>
            </el-button>
          </div>
        </el-carousel-item>
      </el-carousel>
    </div>

    <!-- 分类导航 -->
    <div class="categories-section">
      <h2>热门分类</h2>
      <div class="categories-grid">
        <div 
          v-for="category in displayCategories" 
          :key="category.id"
          class="category-card"
          @click="goToCategory(category.id)"
        >
          <div class="category-icon" :style="{ backgroundColor: getCategoryIcon(category.cname).color }">
            <el-icon size="24"><component :is="getCategoryIcon(category.cname).icon" /></el-icon>
          </div>
          <h4>{{ category.cname }}</h4>
          <p>{{ category.description }}</p>
        </div>
      </div>
    </div>

    <!-- 最新物品 -->
    <div class="latest-items-section">
      <div class="section-header">
        <h2>最新发布</h2>
        <el-button type="primary" link @click="$router.push('/items')">
          查看全部 <el-icon><ArrowRight /></el-icon>
        </el-button>
      </div>
      <div class="items-grid">
        <div 
          v-for="item in latestItems" 
          :key="item.iid"
          class="item-card"
          @click="goToItem(item.iid)"
        >
          <div class="item-image">
            <img :src="item.images?.[0] || '/src/assets/images/item-placeholder.jpg'" :alt="item.iname" />
            <div class="item-status" v-if="item.status === 'available'">
              <el-tag type="success" size="small">可租用</el-tag>
            </div>
          </div>
          <div class="item-info">
            <h4>{{ item.iname }}</h4>
            <p class="item-category">{{ item.category_name }}</p>
            <p class="item-location">
              <el-icon><LocationFilled /></el-icon>
              {{ item.location }}
            </p>
            <div class="item-price">¥{{ item.rent_price }}/天</div>
            <div class="item-stats">
              <span><el-icon><View /></el-icon> {{ item.view_count || 0 }}</span>
              <span><el-icon><ShoppingCart /></el-icon> {{ item.rent_count || 0 }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 热门物品 -->
    <div class="popular-items-section">
      <div class="section-header">
        <h2>热门推荐</h2>
        <el-button type="primary" link @click="$router.push('/items?sort=popular')">
          查看更多 <el-icon><ArrowRight /></el-icon>
        </el-button>
      </div>
      <div class="items-grid">
        <div 
          v-for="item in popularItems" 
          :key="item.iid"
          class="item-card"
          @click="goToItem(item.iid)"
        >
          <div class="item-image">
            <img :src="item.images?.[0] || '/src/assets/images/item-placeholder.jpg'" :alt="item.iname" />
            <div class="item-status" v-if="item.status === 'available'">
              <el-tag type="success" size="small">可租用</el-tag>
            </div>
          </div>
          <div class="item-info">
            <h4>{{ item.iname }}</h4>
            <p class="item-category">{{ item.category_name }}</p>
            <p class="item-location">
              <el-icon><LocationFilled /></el-icon>
              {{ item.location }}
            </p>
            <div class="item-price">¥{{ item.rent_price }}/天</div>
            <div class="item-stats">
              <span><el-icon><View /></el-icon> {{ item.view_count || 0 }}</span>
              <span><el-icon><ShoppingCart /></el-icon> {{ item.rent_count || 0 }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 统计信息 -->
    <div class="stats-section">
      <div class="stats-grid">
        <div class="stat-item">
          <div class="stat-number">{{ stats.totalUsers }}</div>
          <div class="stat-label">注册用户</div>
        </div>
        <div class="stat-item">
          <div class="stat-number">{{ stats.totalItems }}</div>
          <div class="stat-label">上架物品</div>
        </div>
        <div class="stat-item">
          <div class="stat-number">{{ stats.totalOrders }}</div>
          <div class="stat-label">成功订单</div>
        </div>
        <div class="stat-item">
          <div class="stat-number">{{ stats.totalCategories }}</div>
          <div class="stat-label">商品分类</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  ArrowRight, Monitor, Camera, Bicycle, Document, House, Grid, View, ShoppingCart, LocationFilled,
  Setting, Star
} from '@element-plus/icons-vue'
import { useAppStore } from '@/store/app'
import { itemApi, categoryApi } from '@/api'

const router = useRouter()
const appStore = useAppStore()

// 基础图标映射
const categoryIcons = {
  '数码产品': { icon: Setting, color: '#409EFF' },
  '生活电器': { icon: Star, color: '#67C23A' },
  '运动器材': { icon: Star, color: '#E6A23C' },
  '学习用品': { icon: Setting, color: '#F56C6C' },
  '交通工具': { icon: Star, color: '#909399' },
  '其他': { icon: Setting, color: '#606266' }
}

// 响应式数据
const latestItems = ref([])
const popularItems = ref([])
const stats = ref({
  totalUsers: 0,
  totalItems: 0,
  totalOrders: 0,
  totalCategories: 0
})

// 轮播图数据
const banners = ref([
  {
    id: 1,
    title: '智享北航，让闲置焕发新生',
    description: '校园闲置资产共享租赁平台，让每一件物品都发挥最大价值',
    buttonText: '立即探索',
    gradient: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)'
  },
  {
    id: 2,
    title: '安全可靠的租赁体验',
    description: '实名认证，信用保障，让每一次交易都放心安心',
    buttonText: '了解更多',
    gradient: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)'
  },
  {
    id: 3,
    title: '发布闲置，获得收益',
    description: '将闲置物品发布到平台，轻松获得额外收入',
    buttonText: '发布物品',
    gradient: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)'
  }
])

// 计算属性
const displayCategories = computed(() => {
  return appStore.categories.slice(0, 6).map(category => ({
    ...category,
    icon: getCategoryIcon(category.cname)
  }))
})

// 方法
const getCategoryIcon = (categoryName) => {
  return categoryIcons[categoryName] || categoryIcons['其他']
}

const goToCategory = (categoryId) => {
  router.push(`/items?category=${categoryId}`)
}

const goToItem = (itemId) => {
  router.push(`/items/${itemId}`)
}

const loadData = async () => {
  try {
    // 加载真实的分类数据
    await appStore.loadCategories()
    console.log('分类数据加载完成')
    
    // 🆕 调用真实的物品列表API
    console.log('正在加载物品列表...')
    const response = await itemApi.getItems({ limit: 8 })
    console.log('物品列表API响应:', response)
    
    if (response && response.data && response.data.data && response.data.data.length > 0) {
      // 处理真实API数据
      const items = response.data.data.map(item => ({
        iid: item.iid,
        iname: item.title, // API返回title字段
        rent_price: parseFloat(item.daily_rent), // API返回daily_rent字段
        images: item.image_urls || ['/src/assets/images/item-placeholder.jpg'],
        category_name: item.category_name,
        location: item.location || item.campus,
        status: item.status,
        view_count: item.view_count || 0,
        rent_count: item.rent_count || 0
      }))
      
      latestItems.value = items
      popularItems.value = [...items] // 暂时使用相同数据
      
      console.log('✅ 首页物品列表加载成功（真实API数据）:', items.length, '个物品')
      ElMessage.success(`✅ 首页加载成功，显示 ${items.length} 个真实物品`)
      
    } else {
      throw new Error('API返回数据为空')
    }
    
  } catch (error) {
    console.log('❌ 加载首页数据失败，使用模拟数据:', error)
    
    // 如果API失败，使用备用模拟数据
    latestItems.value = [
      { iid: 1, iname: 'MacBook Pro 16寸', rent_price: 100, images: ['/src/assets/images/item-placeholder.jpg'], category_name: '数码产品', location: '北京航空航天大学', status: 'available' },
      { iid: 2, iname: '索尼相机A7III', rent_price: 150, images: ['/src/assets/images/item-placeholder.jpg'], category_name: '数码产品', location: '北京航空航天大学', status: 'available' },
      { iid: 3, iname: 'iPad Pro', rent_price: 80, images: ['/src/assets/images/item-placeholder.jpg'], category_name: '数码产品', location: '北京航空航天大学', status: 'available' },
      { iid: 4, iname: '戴森吹风机', rent_price: 30, images: ['/src/assets/images/item-placeholder.jpg'], category_name: '生活电器', location: '北京航空航天大学', status: 'available' }
    ]
    popularItems.value = [...latestItems.value]
    
    ElMessage.warning('⚠️ 使用模拟数据（API连接失败）')
  }
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.home-page {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

/* 轮播横幅样式 */
.banner-section {
  margin-bottom: 60px;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
}

.banner-content {
  height: 300px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  text-align: center;
  color: white;
  padding: 40px;
}

.banner-content h3 {
  font-size: 2.5rem;
  font-weight: bold;
  margin-bottom: 16px;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);
}

.banner-content p {
  font-size: 1.2rem;
  margin-bottom: 32px;
  opacity: 0.95;
  max-width: 600px;
}

/* 分类样式 */
.categories-section {
  margin-bottom: 60px;
}

.categories-section h2 {
  text-align: center;
  margin-bottom: 40px;
  font-size: 2rem;
  color: #303133;
}

.categories-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 24px;
}

.category-card {
  background: white;
  border-radius: 12px;
  padding: 24px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s ease;
  border: 1px solid #f0f0f0;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
}

.category-card:hover {
  transform: translateY(-8px);
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.12);
}

.category-icon {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 16px;
  color: white;
}

.category-card h4 {
  font-size: 1.1rem;
  margin-bottom: 8px;
  color: #303133;
}

.category-card p {
  font-size: 0.9rem;
  color: #909399;
  line-height: 1.4;
}

/* 物品网格样式 */
.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 32px;
}

.section-header h2 {
  font-size: 1.8rem;
  color: #303133;
}

.latest-items-section,
.popular-items-section {
  margin-bottom: 60px;
}

.items-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 24px;
}

.item-card {
  background: white;
  border-radius: 12px;
  overflow: hidden;
  cursor: pointer;
  transition: all 0.3s ease;
  border: 1px solid #f0f0f0;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
}

.item-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.12);
}

.item-image {
  width: 100%;
  height: 200px;
  overflow: hidden;
  position: relative;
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

.item-info {
  padding: 20px;
}

.item-info h4 {
  font-size: 1.1rem;
  margin-bottom: 8px;
  color: #303133;
  font-weight: 600;
}

.item-desc {
  font-size: 0.9rem;
  color: #909399;
  margin-bottom: 12px;
  overflow: hidden;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  -webkit-box-orient: vertical;
}

.item-price {
  font-size: 1.2rem;
  color: #f56c6c;
  font-weight: bold;
  margin-bottom: 12px;
}

.item-stats {
  display: flex;
  justify-content: space-between;
  font-size: 0.8rem;
  color: #909399;
}

.item-stats span {
  display: flex;
  align-items: center;
  gap: 4px;
}

/* 统计信息样式 */
.stats-section {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 16px;
  padding: 40px;
  color: white;
  margin-bottom: 40px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 32px;
}

.stat-item {
  text-align: center;
}

.stat-number {
  font-size: 2.5rem;
  font-weight: bold;
  margin-bottom: 8px;
}

.stat-label {
  font-size: 1rem;
  opacity: 0.9;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .home-page {
    padding: 16px;
  }
  
  .banner-content h3 {
    font-size: 1.8rem;
  }
  
  .banner-content p {
    font-size: 1rem;
  }
  
  .categories-grid {
    grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
    gap: 16px;
  }
  
  .category-card {
    padding: 16px;
  }
  
  .items-grid {
    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
    gap: 16px;
  }
  
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
    gap: 24px;
  }
  
  .stat-number {
    font-size: 2rem;
  }
}
</style>