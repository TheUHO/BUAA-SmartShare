<template>
  <div class="home-page">
    <!-- 轮播横幅 -->
    <div class="banner-section">
      <el-carousel height="300px" indicator-position="outside">
        <el-carousel-item v-for="banner in banners" :key="banner.id">
          <div class="banner-item" :style="{ backgroundImage: `url(${banner.image})` }">
            <div class="banner-content">
              <h2>{{ banner.title }}</h2>
              <p>{{ banner.subtitle }}</p>
              <el-button type="primary" size="large" @click="banner.action">
                {{ banner.buttonText }}
              </el-button>
            </div>
          </div>
        </el-carousel-item>
      </el-carousel>
    </div>

    <!-- 分类导航 -->
    <div class="categories-section">
      <div class="section-header">
        <h3>热门分类</h3>
        <el-button text @click="$router.push('/items')">
          查看全部 <el-icon><ArrowRight /></el-icon>
        </el-button>
      </div>

      <div class="categories-grid">
        <div
          v-for="category in displayCategories"
          :key="category.cid"
          class="category-card"
          @click="goToCategory(category.cid)"
        >
          <div class="category-icon">
            <el-icon :size="32" :color="category.color">
              <component :is="category.icon" />
            </el-icon>
          </div>
          <h4>{{ category.cname }}</h4>
          <p>{{ category.description }}</p>
          <span class="item-count">{{ category.item_count || 0 }} 件物品</span>
        </div>
      </div>
    </div>

    <!-- 最新物品 -->
    <div class="latest-items-section">
      <div class="section-header">
        <h3>最新发布</h3>
        <el-button text @click="$router.push('/items?sort=latest')">
          查看更多 <el-icon><ArrowRight /></el-icon>
        </el-button>
      </div>

      <div class="items-grid" v-loading="itemsLoading">
        <div
          v-for="item in latestItems"
          :key="item.iid"
          class="item-card"
          @click="goToItemDetail(item.iid)"
        >
          <div class="item-image">
            <img :src="item.image_urls?.[0] || '/placeholder.jpg'" :alt="item.title" />
            <div class="item-status" :class="item.status">
              {{ getStatusText(item.status) }}
            </div>
          </div>

          <div class="item-info">
            <h4 class="item-title">{{ item.title }}</h4>
            <p class="item-description">{{ item.description }}</p>

            <div class="item-meta">
              <div class="price-info">
                <span class="daily-rent">¥{{ item.daily_rent }}/天</span>
                <span class="deposit">押金: ¥{{ item.deposit }}</span>
              </div>

              <div class="location-info">
                <el-icon><LocationInformation /></el-icon>
                <span>{{ item.campus }}</span>
              </div>
            </div>

            <div class="item-footer">
              <div class="owner-info">
                <el-avatar :size="24" :src="item.owner_avatar">
                  {{ item.owner_name?.charAt(0) }}
                </el-avatar>
                <span>{{ item.owner_name }}</span>
              </div>

              <div class="item-stats">
                <span><el-icon><View /></el-icon> {{ item.view_count }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 热门物品 -->
    <div class="popular-items-section">
      <div class="section-header">
        <h3>热门物品</h3>
        <el-button text @click="$router.push('/items?sort=popular')">
          查看更多 <el-icon><ArrowRight /></el-icon>
        </el-button>
      </div>

      <div class="items-grid" v-loading="popularLoading">
        <div
          v-for="item in popularItems"
          :key="item.iid"
          class="item-card"
          @click="goToItemDetail(item.iid)"
        >
          <div class="item-image">
            <img :src="item.image_urls?.[0] || '/placeholder.jpg'" :alt="item.title" />
            <div class="hot-badge">🔥 热门</div>
          </div>

          <div class="item-info">
            <h4 class="item-title">{{ item.title }}</h4>
            <div class="item-meta">
              <div class="price-info">
                <span class="daily-rent">¥{{ item.daily_rent }}/天</span>
              </div>
              <div class="stats">
                <span><el-icon><View /></el-icon> {{ item.view_count }}</span>
                <span><el-icon><ShoppingCart /></el-icon> {{ item.rent_count }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 平台统计 -->
    <div class="statistics-section">
      <div class="stats-container">
        <div class="stat-item">
          <div class="stat-number">{{ statistics.totalItems }}</div>
          <div class="stat-label">物品总数</div>
        </div>
        <div class="stat-item">
          <div class="stat-number">{{ statistics.totalUsers }}</div>
          <div class="stat-label">注册用户</div>
        </div>
        <div class="stat-item">
          <div class="stat-number">{{ statistics.totalOrders }}</div>
          <div class="stat-label">成功订单</div>
        </div>
        <div class="stat-item">
          <div class="stat-number">{{ statistics.totalSavings }}</div>
          <div class="stat-label">节省金额(元)</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import {
  ArrowRight, LocationInformation, View, ShoppingCart,
  Monitor, Phone, Basketball, Reading, Goods, More
} from '@element-plus/icons-vue'
import { useAppStore } from '@/store/app'
import { itemApi, categoryApi } from '@/api'
import { request } from '@/utils/request'

const router = useRouter()
const appStore = useAppStore()

// 数据状态
const itemsLoading = ref(false)
const popularLoading = ref(false)
const latestItems = ref([])
const popularItems = ref([])
const statistics = ref({
  totalItems: 0,
  totalUsers: 0,
  totalOrders: 0,
  totalSavings: 0
})

// 轮播横幅数据
const banners = ref([
  {
    id: 1,
    title: '智享北航',
    subtitle: '让闲置物品发挥最大价值，共建绿色校园',
    buttonText: '立即体验',
    image: '/banner1.jpg',
    action: () => router.push('/items')
  },
  {
    id: 2,
    title: '免费发布物品',
    subtitle: '一键发布，让你的闲置物品找到新主人',
    buttonText: '发布物品',
    image: '/banner2.jpg',
    action: () => router.push('/publish')
  },
  {
    id: 3,
    title: '信用保障',
    subtitle: '完善的信用体系，让每一次交易都更安心',
    buttonText: '了解更多',
    image: '/banner3.jpg',
    action: () => router.push('/about')
  }
])

// 分类图标映射
const categoryIcons = {
  '数码产品': { icon: Monitor, color: '#409EFF' },
  '生活电器': { icon: Phone, color: '#67C23A' },
  '运动器材': { icon: Basketball, color: '#E6A23C' },
  '学习用品': { icon: Reading, color: '#F56C6C' },
  '交通工具': { icon: Goods, color: '#909399' }
}

// 显示的分类（前6个，过滤掉category=6的"其他"分类）
const displayCategories = computed(() => {
  return appStore.categories
    .filter(category => category.cid !== 6)  // 过滤掉category=6的"其他"分类
    .slice(0, 6)  // 取前6个
    .map(category => ({
      ...category,
      ...categoryIcons[category.cname] || { icon: More, color: '#606266' }  // 默认图标
    }))
})

// 获取状态文本
const getStatusText = (status) => {
  const statusMap = {
    'available': '可租借',
    'rented': '已租出',
    'maintenance': '维护中',
    'unavailable': '不可用'
  }
  return statusMap[status] || status
}

// 跳转到分类页面
const goToCategory = (cid) => {
  router.push(`/items?category=${cid}`)
}

// 跳转到物品详情
const goToItemDetail = (iid) => {
  router.push(`/items/${iid}`)
}

// 获取最新物品
const fetchLatestItems = async () => {
  try {
    itemsLoading.value = true
    const response = await itemApi.getItems({
      limit: 8,
      offset: 0,
      sortBy: 'created_at',
      status: 'available'
    })
    // 为每个物品补充 owner_avatar（如果后端未提供）
    latestItems.value = (response.data || []).map(it => ({
      ...it,
      owner_avatar: it.owner_avatar || `https://api.dicebear.com/7.x/avataaars/svg?seed=${it.owner_name}`
    }))
  } catch (error) {
    console.error('获取最新物品失败:', error)
  } finally {
    itemsLoading.value = false
  }
}

// 获取热门物品
const fetchPopularItems = async () => {
  try {
    popularLoading.value = true
    const response = await itemApi.getItems({
      limit: 6,
      offset: 0,
      sortBy: 'view_count',
      status: 'available'
    })
    popularItems.value = (response.data || []).map(it => ({
      ...it,
      owner_avatar: it.owner_avatar || `https://api.dicebear.com/7.x/avataaars/svg?seed=${it.owner_name}`
    }))
  } catch (error) {
    console.error('获取热门物品失败:', error)
  } finally {
    popularLoading.value = false
  }
}

// 获取平台统计
const fetchStatistics = async () => {
  try {
    // 调用后端统计API：GET /api/statistics/
    const response = await request({
      url: '/api/statistics/',
      method: 'get'
    })

    if (response && response.status === 'success') {
      statistics.value = response.data || {
        totalItems: 0,
        totalUsers: 0,
        totalOrders: 0,
        totalSavings: 0
      }
    }
  } catch (error) {
    console.error('获取统计数据失败:', error)
    // 失败时使用零值默认数据
    statistics.value = {
      totalItems: 0,
      totalUsers: 0,
      totalOrders: 0,
      totalSavings: 0
    }
  }
}

onMounted(() => {
  fetchLatestItems()
  fetchPopularItems()
  fetchStatistics()
})
</script>

<style scoped>
.home-page {
  max-width: 1200px;
  margin: 0 auto;
}

/* 轮播横幅 */
.banner-section {
  margin-bottom: 40px;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.banner-item {
  height: 300px;
  background-size: cover;
  background-position: center;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.banner-item::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.3);
}

.banner-content {
  text-align: center;
  color: white;
  z-index: 1;
  position: relative;
}

.banner-content h2 {
  font-size: 36px;
  margin-bottom: 12px;
  font-weight: bold;
}

.banner-content p {
  font-size: 18px;
  margin-bottom: 24px;
  opacity: 0.9;
}

/* 通用区块样式 */
.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.section-header h3 {
  font-size: 24px;
  font-weight: bold;
  color: #303133;
  margin: 0;
}

/* 分类网格 */
.categories-section {
  margin-bottom: 48px;
}

.categories-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 20px;
}

.category-card {
  background: white;
  border-radius: 12px;
  padding: 24px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.category-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.15);
}

.category-icon {
  margin-bottom: 16px;
}

.category-card h4 {
  font-size: 16px;
  font-weight: bold;
  margin: 0 0 8px 0;
  color: #303133;
}

.category-card p {
  font-size: 12px;
  color: #909399;
  margin: 0 0 12px 0;
  line-height: 1.5;
}

.item-count {
  font-size: 12px;
  color: #409EFF;
  font-weight: 500;
}

/* 物品网格 */
.latest-items-section,
.popular-items-section {
  margin-bottom: 48px;
}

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
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.item-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.15);
}

.item-image {
  height: 180px;
  position: relative;
  overflow: hidden;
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
  top: 12px;
  left: 12px;
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 500;
  color: white;
}

.item-status.available {
  background: #67C23A;
}

.item-status.rented {
  background: #E6A23C;
}

.hot-badge {
  position: absolute;
  top: 12px;
  right: 12px;
  background: #FF4757;
  color: white;
  padding: 4px 8px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 500;
}

.item-info {
  padding: 16px;
}

.item-title {
  font-size: 16px;
  font-weight: bold;
  margin: 0 0 8px 0;
  color: #303133;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.item-description {
  font-size: 14px;
  color: #606266;
  margin: 0 0 12px 0;
  line-height: 1.5;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.item-meta {
  margin-bottom: 12px;
}

.price-info {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.daily-rent {
  font-size: 18px;
  font-weight: bold;
  color: #F56C6C;
}

.deposit {
  font-size: 12px;
  color: #909399;
}

.location-info {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  color: #909399;
}

.item-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.owner-info {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
  color: #606266;
}

.item-stats {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 12px;
  color: #909399;
}

.stats {
  display: flex;
  gap: 12px;
  font-size: 12px;
  color: #909399;
}

/* 统计数据 */
.statistics-section {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 12px;
  padding: 40px;
  margin-bottom: 40px;
}

.stats-container {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 32px;
  text-align: center;
}

.stat-item {
  color: white;
}

.stat-number {
  font-size: 36px;
  font-weight: bold;
  margin-bottom: 8px;
}

.stat-label {
  font-size: 16px;
  opacity: 0.8;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .banner-content h2 {
    font-size: 28px;
  }

  .banner-content p {
    font-size: 16px;
  }

  .categories-grid {
    grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
    gap: 16px;
  }

  .category-card {
    padding: 16px;
  }

  .items-grid {
    grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
    gap: 16px;
  }

  .stats-container {
    grid-template-columns: repeat(2, 1fr);
    gap: 20px;
  }

  .stat-number {
    font-size: 28px;
  }
}
</style>