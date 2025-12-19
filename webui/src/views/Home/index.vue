<template>
  <div class="home-page">
    <!-- 第一屏：左分类 + 中轮播 + 右个人卡片 -->
    <div class="first-screen">
      <el-row :gutter="20">
        <!-- 左侧分类 (20%) -->
        <el-col :span="5">
          <div class="side-categories">
            <div class="side-categories-header">
              <el-icon><Grid /></el-icon>
              <span>全部分类</span>
            </div>
            <div class="side-categories-list">
              <div
                v-for="category in appStore.categories.filter(c => c.cid !== 6)"
                :key="category.cid"
                class="side-category-item"
                @click="goToCategory(category.cid)"
              >
                <div class="category-main">
                  <el-icon><component :is="getCategoryIcon(category.cname)" /></el-icon>
                  <span>{{ category.cname }}</span>
                </div>
                <el-icon class="arrow"><ArrowRight /></el-icon>
              </div>
              <!-- 补全一些占位分类以保持高度一致 -->
              <div class="side-category-item placeholder" v-for="i in Math.max(0, 6 - appStore.categories.length)" :key="'p'+i">
                <span>更多精彩...</span>
              </div>
            </div>
          </div>
        </el-col>

        <!-- 中间轮播 (14/24 -> 约60%) -->
        <el-col :span="14">
          <div class="banner-section">
            <el-carousel height="400px" indicator-position="outside">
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
        </el-col>

        <!-- 右侧个人简略卡片 (5/24 -> 约20%) -->
        <el-col :span="5">
          <div class="user-brief-card">
            <div class="user-card-header">
              <el-avatar :size="64" :src="userStore.userInfo?.avatar_url">
                {{ userStore.username?.charAt(0)?.toUpperCase() || '?' }}
              </el-avatar>
              <div class="user-welcome">
                <p class="greeting">Hi, {{ userStore.isLoggedIn ? userStore.username : '北航学子' }}</p>
                <p class="welcome-text">欢迎来到智享北航</p>
              </div>
            </div>

            <div class="user-stats-brief" v-if="userStore.isLoggedIn">
              <div class="stat-item" @click="$router.push('/profile?tab=wallet')">
                <span class="stat-value">¥{{ userStore.userInfo?.coin || 0 }}</span>
                <span class="stat-label">余额</span>
              </div>
              <div class="stat-item" @click="$router.push('/profile?tab=credit')">
                <span class="stat-value">{{ userStore.userInfo?.credit_score || 0 }}</span>
                <span class="stat-label">信用分</span>
              </div>
              <div class="stat-item" @click="$router.push('/orders/my-rentals')">
                <span class="stat-value">{{ userStore.userInfo?.order_count || 0 }}</span>
                <span class="stat-label">订单</span>
              </div>
            </div>

            <div class="user-actions-brief">
              <template v-if="userStore.isLoggedIn">
                <el-button type="primary" class="action-btn" @click="$router.push('/publish')">发布物品</el-button>
                <el-button class="action-btn" @click="$router.push('/profile')">个人中心</el-button>
              </template>
              <template v-else>
                <el-button type="primary" class="action-btn" @click="$router.push('/login')">立即登录</el-button>
                <el-button class="action-btn" @click="$router.push('/register')">免费注册</el-button>
              </template>
            </div>

            <div class="notice-brief">
              <div class="notice-header">
                <span>平台公告</span>
                <el-button link type="primary">更多</el-button>
              </div>
              <ul class="notice-list">
                <li><el-tag size="small" type="danger">热门</el-tag> 寒假闲置物品托管服务开启</li>
                <li><el-tag size="small" type="info">公告</el-tag> 平台信用分体系升级说明</li>
                <li><el-tag size="small" type="success">活动</el-tag> 邀请好友赢取北航文创</li>
              </ul>
            </div>
          </div>
        </el-col>
      </el-row>
    </div>

    <!-- 分类导航 (保留但样式调整) -->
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

    </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import {
  ArrowRight, LocationInformation, View, ShoppingCart,
  Monitor, Phone, Basketball, Reading, Goods, More, Grid
} from '@element-plus/icons-vue'
import { useAppStore } from '@/store/app'
import { useUserStore } from '@/store/user'
import { itemApi, categoryApi } from '@/api'
import { request } from '@/utils/request'

const router = useRouter()
const appStore = useAppStore()
const userStore = useUserStore()

// 数据状态
const itemsLoading = ref(false)
const popularLoading = ref(false)
const latestItems = ref([])
const popularItems = ref([])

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

const getCategoryIcon = (name) => {
  return categoryIcons[name]?.icon || More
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
      limit: 10,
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
      limit: 10,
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


onMounted(() => {
  fetchLatestItems()
  fetchPopularItems()
})
</script>

<style scoped>
.home-page {
  max-width: 1400px;
  margin: 0 auto;
  padding: 20px;
}

/* 第一屏布局 */
.first-screen {
  margin-bottom: 40px;
}

/* 左侧分类列表 */
.side-categories {
  background: white;
  border-radius: 12px;
  height: 400px;
  display: flex;
  flex-direction: column;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
  overflow: hidden;
  border: 1px solid #ebeef5;
}

.side-categories-header {
  padding: 15px 20px;
  background: #409eff;
  color: white;
  font-weight: bold;
  display: flex;
  align-items: center;
  gap: 10px;
}

.side-categories-list {
  flex: 1;
  padding: 10px 0;
}

.side-category-item {
  padding: 12px 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  cursor: pointer;
  transition: all 0.3s;
  color: #606266;
}

.side-category-item:hover {
  background-color: #f5f7fa;
  color: #409eff;
}

.category-main {
  display: flex;
  align-items: center;
  gap: 12px;
}

.side-category-item .arrow {
  font-size: 12px;
  color: #c0c4cc;
}

.side-category-item.placeholder {
  cursor: default;
  color: #c0c4cc;
  font-style: italic;
}

.side-category-item.placeholder:hover {
  background: transparent;
}

/* 轮播横幅 */
.banner-section {
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.banner-item {
  height: 400px;
  background-size: cover;
  background-position: center;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

/* 右侧个人卡片 */
.user-brief-card {
  background: white;
  border-radius: 12px;
  height: 400px;
  padding: 24px;
  display: flex;
  flex-direction: column;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
  border: 1px solid #ebeef5;
  box-sizing: border-box;
}

.user-card-header {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  margin-bottom: 20px;
}

.user-welcome {
  margin-top: 12px;
}

.greeting {
  font-size: 16px;
  font-weight: bold;
  color: #303133;
  margin: 0;
}

.welcome-text {
  font-size: 12px;
  color: #909399;
  margin: 4px 0 0 0;
}

.user-stats-brief {
  display: flex;
  justify-content: space-around;
  margin-bottom: 20px;
  padding: 15px 0;
  border-top: 1px solid #f0f2f5;
  border-bottom: 1px solid #f0f2f5;
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  cursor: pointer;
}

.stat-value {
  font-size: 16px;
  font-weight: bold;
  color: #409eff;
}

.stat-label {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
}

.user-actions-brief {
  display: flex;
  gap: 10px;
  margin-bottom: 20px;
}

.action-btn {
  flex: 1;
  padding: 8px 0;
}

.notice-brief {
  flex: 1;
  background: #f8f9fb;
  border-radius: 8px;
  padding: 12px;
  overflow: hidden;
}

.notice-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
  font-size: 13px;
  font-weight: bold;
  color: #303133;
}

.notice-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.notice-list li {
  font-size: 12px;
  color: #606266;
  margin-bottom: 8px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  display: flex;
  align-items: center;
  gap: 6px;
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

  }
</style>