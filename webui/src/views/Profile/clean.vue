<template>
  <div class="profile-page">
    <div class="profile-container">
      <!-- 侧边导航 -->
      <div class="profile-sidebar">
        <div class="user-card">
          <el-avatar :size="80" :src="userInfo.avatar">
            {{ userInfo.username?.charAt(0).toUpperCase() }}
          </el-avatar>
          <h3>{{ userInfo.username }}</h3>
          <p class="user-role">{{ getRoleText(userInfo.role) }}</p>
          <div class="user-stats">
            <div class="stat-item">
              <span class="stat-value">{{ userInfo.credit_score || 100 }}</span>
              <span class="stat-label">信用分</span>
            </div>
            <div class="stat-item">
              <span class="stat-value">{{ userInfo.coin || 0 }}</span>
              <span class="stat-label">智享币</span>
            </div>
          </div>
        </div>

        <el-menu
          :default-active="activeTab"
          class="profile-menu"
          @select="handleMenuSelect"
        >
          <el-menu-item index="overview">
            <el-icon><User /></el-icon>
            <span>个人信息</span>
          </el-menu-item>
          <el-menu-item index="items">
            <el-icon><ShoppingBag /></el-icon>
            <span>我的物品</span>
          </el-menu-item>
          <el-menu-item index="orders">
            <el-icon><Document /></el-icon>
            <span>订单管理</span>
          </el-menu-item>
        </el-menu>
      </div>

      <!-- 主内容区域 -->
      <div class="profile-content">
        <!-- 个人信息 -->
        <div v-if="activeTab === 'overview'" class="content-section">
          <h2 class="section-title">个人信息</h2>
          
          <div class="overview-content">
            <!-- 用户统计卡片 -->
            <div class="stats-cards">
              <el-row :gutter="20">
                <el-col :span="6">
                  <div class="stat-card">
                    <div class="stat-icon" style="background: #ecf5ff; color: #409eff;">
                      <el-icon :size="24"><ShoppingBag /></el-icon>
                    </div>
                    <div class="stat-info">
                      <div class="stat-number">{{ userStats.itemsCount }}</div>
                      <div class="stat-text">发布物品</div>
                    </div>
                  </div>
                </el-col>
                <el-col :span="6">
                  <div class="stat-card">
                    <div class="stat-icon" style="background: #f0f9ff; color: #67c23a;">
                      <el-icon :size="24"><Document /></el-icon>
                    </div>
                    <div class="stat-info">
                      <div class="stat-number">{{ userStats.ordersCount }}</div>
                      <div class="stat-text">出租订单</div>
                    </div>
                  </div>
                </el-col>
                <el-col :span="6">
                  <div class="stat-card">
                    <div class="stat-icon" style="background: #fef0f0; color: #f56c6c;">
                      <el-icon :size="24"><Star /></el-icon>
                    </div>
                    <div class="stat-info">
                      <div class="stat-number">{{ userStats.favoritesCount }}</div>
                      <div class="stat-text">收藏物品</div>
                    </div>
                  </div>
                </el-col>
                <el-col :span="6">
                  <div class="stat-card">
                    <div class="stat-icon" style="background: #fdf6ec; color: #e6a23c;">
                      <el-icon :size="24"><ChatDotRound /></el-icon>
                    </div>
                    <div class="stat-info">
                      <div class="stat-number">{{ userStats.messagesCount }}</div>
                      <div class="stat-text">未读消息</div>
                    </div>
                  </div>
                </el-col>
              </el-row>
            </div>

            <!-- 用户详细信息 -->
            <div class="user-details">
              <h3>基本信息</h3>
              <el-descriptions :column="2" border>
                <el-descriptions-item label="用户名">
                  {{ userInfo.username }}
                </el-descriptions-item>
                <el-descriptions-item label="邮箱">
                  {{ userInfo.email }}
                </el-descriptions-item>
                <el-descriptions-item label="用户类型">
                  <el-tag :type="userInfo.role === 'admin' ? 'danger' : 'primary'">
                    {{ getRoleText(userInfo.role) }}
                  </el-tag>
                </el-descriptions-item>
                <el-descriptions-item label="注册时间">
                  {{ userInfo.created_at }}
                </el-descriptions-item>
                <el-descriptions-item label="信用分数">
                  <div style="display: flex; align-items: center; gap: 8px;">
                    <el-rate 
                      :model-value="Math.round(userInfo.credit_score / 20)" 
                      :max="5" 
                      disabled 
                      size="small"
                    />
                    <span style="color: #ff9900; font-weight: bold;">{{ userInfo.credit_score }}/100</span>
                  </div>
                </el-descriptions-item>
                <el-descriptions-item label="智享币">
                  <span style="color: #f56c6c; font-weight: bold;">
                    <el-icon><Money /></el-icon>
                    {{ userInfo.coin }}
                  </span>
                </el-descriptions-item>
              </el-descriptions>
            </div>
          </div>
        </div>

        <!-- 我的物品 -->
        <div v-if="activeTab === 'items'" class="content-section">
          <h2 class="section-title">我的物品</h2>
          <p>物品管理功能开发中...</p>
        </div>

        <!-- 订单管理 -->
        <div v-if="activeTab === 'orders'" class="content-section">
          <h2 class="section-title">订单管理</h2>
          <p>订单管理功能开发中...</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { 
  User, 
  ShoppingBag, 
  Document, 
  Star, 
  ChatDotRound, 
  Wallet, 
  Setting,
  TrendCharts,
  Money
} from '@element-plus/icons-vue'
import { useUserStore } from '@/store/user'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

// 响应式数据
const activeTab = ref('overview')

// 计算属性
const userInfo = computed(() => userStore.userInfo || {})

// 用户统计数据
const userStats = computed(() => ({
  itemsCount: 3,
  ordersCount: 5,
  favoritesCount: 12,
  messagesCount: 2
}))

// 辅助方法
const getRoleText = (role) => {
  const roleMap = {
    'student': '学生用户',
    'teacher': '教师用户',
    'admin': '管理员'
  }
  return roleMap[role] || '普通用户'
}

const handleMenuSelect = (index) => {
  activeTab.value = index
  // 更新URL
  router.push({ query: { tab: index } })
}

onMounted(() => {
  console.log('=== Profile 页面调试信息 ===')
  console.log('userStore.isLoggedIn:', userStore.isLoggedIn)
  console.log('userStore.userInfo:', userStore.userInfo)
  
  // 检查登录状态
  if (!userStore.isLoggedIn) {
    console.log('用户未登录，跳转到登录页')
    ElMessage.warning('请先登录')
    router.push('/login?redirect=/profile')
    return
  }

  // 从URL获取tab参数
  if (route.query.tab) {
    activeTab.value = route.query.tab
  }
  
  console.log('Profile 页面加载完成')
})
</script>

<style scoped>
.profile-page {
  min-height: calc(100vh - 60px);
  background: #f5f7fa;
  padding: 20px;
}

.profile-container {
  max-width: 1200px;
  margin: 0 auto;
  display: grid;
  grid-template-columns: 260px 1fr;
  gap: 20px;
}

/* 侧边栏样式 */
.profile-sidebar {
  background: white;
  border-radius: 12px;
  overflow: hidden;
  height: fit-content;
  position: sticky;
  top: 80px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
}

.user-card {
  padding: 24px;
  text-align: center;
  border-bottom: 1px solid #f0f0f0;
}

.user-card h3 {
  margin: 12px 0 4px;
  font-size: 18px;
  color: #303133;
}

.user-role {
  color: #909399;
  font-size: 14px;
  margin: 0;
}

.user-stats {
  display: flex;
  justify-content: space-around;
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid #f0f0f0;
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.stat-value {
  font-size: 20px;
  font-weight: bold;
  color: #409eff;
  margin-bottom: 4px;
}

.stat-label {
  font-size: 12px;
  color: #909399;
}

.profile-menu {
  border: none;
}

.profile-menu .el-menu-item {
  height: 48px;
  line-height: 48px;
  margin: 4px 8px;
  border-radius: 8px;
}

.profile-menu .el-menu-item.is-active {
  background-color: #ecf5ff;
  color: #409eff;
}

/* 内容区域样式 */
.profile-content {
  background: white;
  border-radius: 12px;
  padding: 24px;
  min-height: 600px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
}

.content-section {
  animation: fadeIn 0.3s ease-in;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.section-title {
  font-size: 20px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 20px 0;
  padding-bottom: 12px;
  border-bottom: 2px solid #f0f0f0;
}

.stats-cards {
  margin-bottom: 32px;
}

.stat-card {
  display: flex;
  align-items: center;
  padding: 20px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
  border: 1px solid #f0f0f0;
  transition: all 0.3s ease;
}

.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.08);
}

.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 16px;
}

.stat-info {
  flex: 1;
}

.stat-number {
  font-size: 24px;
  font-weight: bold;
  color: #303133;
  margin-bottom: 4px;
}

.stat-text {
  font-size: 14px;
  color: #909399;
}

.user-details {
  margin-top: 32px;
}

.user-details h3 {
  margin-bottom: 16px;
  color: #303133;
  font-size: 16px;
  font-weight: 600;
}

@media (max-width: 768px) {
  .profile-page {
    padding: 12px;
  }

  .profile-container {
    grid-template-columns: 1fr;
    gap: 12px;
  }

  .profile-sidebar {
    position: static;
  }

  .profile-content {
    padding: 16px;
  }

  .user-card {
    padding: 16px;
  }
}
</style>