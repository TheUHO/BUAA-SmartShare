<template>
  <div class="home-page">
    <!-- 轮播横幅 -->
    <div class="banner-section">
      <el-carousel height="300px" indicator-position="outside">
        <el-carousel-item v-for="banner in banners" :key="banner.id">
          <div class="banner-content" :style="{ background: banner.gradient }">
            <h3>{{ banner.title }}</h3>
            <p>{{ banner.description }}</p>
            <el-button type="primary" size="large" @click="handleBannerClick(banner)">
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
  '交通工具': { icon: Star, color: '#909399' }
}

// 响应式数据
const latestItems = ref([])
const popularItems = ref([])

// 轮播图数据
const banners = ref([
  {
    id: 1,
    title: '智享北航，让闲置焕发新生',
    description: '校园闲置资产共享租赁平台，让每一件物品都发挥最大价值',
    buttonText: '立即探索',
    gradient: 'linear-gradient(135deg, #005BAC 0%, #4FACFE 100%)'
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
    gradient: 'linear-gradient(135deg, #11998e 0%, #38ef7d 100%)'
  }
])

// 计算属性
const displayCategories = computed(() => {
  return appStore.categories
    .filter(category => category.cid !== 6)  // 过滤掉category=6的"其他"分类
    .slice(0, 6)  // 取前6个
    .map(category => ({
      ...category,
      icon: getCategoryIcon(category.cname)
    }))
})

// 方法
const getCategoryIcon = (categoryName) => {
  return categoryIcons[categoryName] || { icon: Grid, color: '#606266' }  // 默认图标
}

const goToCategory = (categoryId) => {
  router.push(`/items?category=${categoryId}`)
}

const goToItem = (itemId) => {
  router.push(`/items/${itemId}`)
}

// 处理横幅按钮点击事件
const handleBannerClick = (banner) => {
  // 根据横幅ID执行不同的操作
  switch (banner.id) {
    case 1:
      // "立即探索" - 跳转到物品列表
      router.push('/items')
      break
    case 2:
      // "了解更多" - 可以跳转到关于页面或帮助中心
      // 暂时跳转到物品列表，等有了关于页面再修改
      router.push('/items')
      break
    case 3:
      // "发布物品" - 跳转到发布页面
      router.push('/publish')
      break
    default:
      // 默认跳转到物品列表
      router.push('/items')
  }
}

const loadLatestItems = async () => {
  try {
    console.log('正在加载最新发布物品...')
    const response = await itemApi.getItems({
      limit: 10,
      sortBy: 'created_at',
      sortOrder: 'desc',
      status: 'available'
    })
    console.log('最新物品API响应:', response)

    // 兼容多种返回格式 (直接数组、DRF分页results、或包装data)
    let itemsData = [];
    if (response && response.data) {
      if (Array.isArray(response.data)) itemsData = response.data;
      else if (Array.isArray(response.data.results)) itemsData = response.data.results;
      else if (Array.isArray(response.data.data)) itemsData = response.data.data;
    }

    if (itemsData.length > 0) {
      // 处理真实API数据
      const items = itemsData.map(item => ({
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
      console.log('最新发布物品加载:', items.length, '个物品')
      return true
    } else {
      console.log('最新发布物品数据为空')
      latestItems.value = []
      return false
    }

  } catch (error) {
    console.log('❌ 加载最新发布物品失败:', error)
    latestItems.value = []
    return false
  }
}

const loadPopularItems = async () => {
  try {
    console.log('正在加载热门推荐物品...')
    const response = await itemApi.getItems({
      limit: 10,
      sortBy: 'view_count',
      sortOrder: 'desc',
      status: 'available'
    })
    console.log('热门物品API响应:', response)

    // 兼容多种返回格式 (直接数组、DRF分页results、或包装data)
    let itemsData = [];
    if (response && response.data) {
      if (Array.isArray(response.data)) itemsData = response.data;
      else if (Array.isArray(response.data.results)) itemsData = response.data.results;
      else if (Array.isArray(response.data.data)) itemsData = response.data.data;
    }

    if (itemsData.length > 0) {
      // 处理真实API数据
      const items = itemsData.map(item => ({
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

      popularItems.value = items
      console.log('热门推荐物品加载:', items.length, '个物品')
      return true
    } else {
      console.log('热门推荐物品数据为空')
      popularItems.value = []
      return false
    }

  } catch (error) {
    console.log('❌ 加载热门推荐物品失败:', error)
    popularItems.value = []
    return false
  }
}

const loadData = async () => {
  try {
    // 加载真实的分类数据
    await appStore.loadCategories()
    console.log('分类数据加载完成')

    // 并行加载最新发布和热门推荐物品
    const [latestLoaded, popularLoaded] = await Promise.all([
      loadLatestItems(),
      loadPopularItems()
    ])

    if (latestLoaded || popularLoaded) {
      const totalLoaded = (latestItems.value?.length || 0) + (popularItems.value?.length || 0)
      ElMessage.success(`首页加载成功，显示 ${totalLoaded} 个物品`)
    } else {
      throw new Error('API返回数据为空')
    }

  } catch (error) {
    console.log('❌ 加载首页数据失败:', error)
    ElMessage.warning('加载首页数据失败')
    latestItems.value = []
    popularItems.value = []
  }
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.home-page {
  max-width: 1600px;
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