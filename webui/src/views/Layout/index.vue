<template>
  <el-container class="layout-container">
    <!-- 顶部导航栏 -->
    <el-header class="header" height="60px">
      <div class="header-content">
        <!-- Logo 和标题 -->
        <div class="logo-section">
          <router-link to="/home" class="logo-link">
            <img src="@/assets/logo.svg" alt="智享北航" class="logo" />
            <span class="title">智享北航</span>
          </router-link>
        </div>

        <!-- 搜索框 -->
        <div class="search-section">
          <el-input
            v-model="searchKeyword"
            placeholder="搜索物品、用户..."
            class="search-input"
            clearable
            @keyup.enter="handleSearch"
          >
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
            <template #append>
              <el-button type="primary" @click="handleSearch">
                搜索
              </el-button>
            </template>
          </el-input>
        </div>

        <!-- 用户操作区 -->
        <div class="user-section">
          <template v-if="userStore.isLoggedIn">
            <!-- 消息通知 -->
            <el-badge :value="unreadCount" :hidden="unreadCount === 0" class="message-badge">
              <el-button
                link
                :icon="ChatLineRound"
                @click="goToMessages"
                class="nav-button"
              >
                消息
              </el-button>
            </el-badge>

            <!-- 发布物品 -->
            <router-link to="/publish" class="publish-button">
              <el-button
                type="primary"
                :icon="Plus"
              >
                发布物品
              </el-button>
            </router-link>

            <!-- 用户菜单 -->
            <el-dropdown @command="handleUserCommand" class="user-dropdown">
              <span class="user-info">
                <el-avatar :size="32" :src="userStore.userInfo?.avatar_url">
                  {{ userStore.username?.charAt(0)?.toUpperCase() }}
                </el-avatar>
                <span class="username">{{ userStore.username }}</span>
                <el-icon class="el-icon--right"><ArrowDown /></el-icon>
              </span>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item command="profile" :icon="User">
                    个人中心
                  </el-dropdown-item>
                  <el-dropdown-item command="orders" :icon="Document">
                    我的订单
                  </el-dropdown-item>
                  <el-dropdown-item command="items" :icon="Goods">
                    物品列表
                  </el-dropdown-item>
                  <el-dropdown-item divided command="logout" :icon="SwitchButton">
                    退出登录
                  </el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>

            <!-- 管理员视图切换按钮（仅管理员可见） -->
            <el-button v-if="userStore.role === 'admin'" type="text" @click="toggleAdminView" style="margin-left:8px">
              {{ adminView ? '切换到用户视图' : '切换到管理员视图' }}
            </el-button>
          </template>

          <template v-else>
            <el-button link @click="goToLogin" class="nav-button">
              登录
            </el-button>
            <el-button type="primary" @click="goToRegister">
              注册
            </el-button>
          </template>
        </div>
      </div>
    </el-header>

    <!-- 主体内容 -->
    <el-container class="main-container">
      <!-- 主要内容区域 -->
      <el-main class="main-content">
        <router-view />
      </el-main>

      <!-- 右侧悬浮导航条 -->
      <div class="floating-sidebar">
        <div class="floating-menu">
          <!-- 如果处于管理员视图，显示管理员管理项 -->
          <template v-if="adminView && userStore.role === 'admin'">
            <el-tooltip content="首页" placement="left">
              <div class="floating-item" @click="$router.push('/home')" :class="{ active: $route.path === '/home' }">
                <el-icon><House /></el-icon>
              </div>
            </el-tooltip>

            <el-tooltip content="用户管理" placement="left">
              <div class="floating-item" @click="$router.push('/admin/users')" :class="{ active: $route.path === '/admin/users' }">
                <el-icon><Management /></el-icon>
              </div>
            </el-tooltip>

            <el-tooltip content="物品管理" placement="left">
              <div class="floating-item" @click="$router.push('/admin/items')" :class="{ active: $route.path === '/admin/items' }">
                <el-icon><Goods /></el-icon>
              </div>
            </el-tooltip>

            <el-tooltip content="发布通知" placement="left">
              <div class="floating-item" @click="$router.push('/admin/notifications')" :class="{ active: $route.path === '/admin/notifications' }">
                <el-icon><Bell /></el-icon>
              </div>
            </el-tooltip>

            <el-tooltip content="处理仲裁" placement="left">
              <div class="floating-item" @click="$router.push('/admin/arbitrations')" :class="{ active: $route.path === '/admin/arbitrations' }">
                <el-icon><Opportunity /></el-icon>
              </div>
            </el-tooltip>
          </template>

          <!-- 普通用户视图（或管理员切换回用户视图） -->
          <template v-else>
            <el-tooltip content="首页" placement="left">
              <div class="floating-item" @click="$router.push('/home')" :class="{ active: $route.path === '/home' }">
                <el-icon><House /></el-icon>
              </div>
            </el-tooltip>

            <el-tooltip content="物品列表" placement="left">
              <div class="floating-item" @click="$router.push('/items')" :class="{ active: $route.path === '/items' }">
                <el-icon><Goods /></el-icon>
              </div>
            </el-tooltip>

            <template v-if="userStore.isLoggedIn">
              <el-popover
                placement="left"
                trigger="hover"
                popper-class="floating-popover"
                :width="160"
              >
                <template #reference>
                  <div class="floating-item" :class="{ active: $route.path.startsWith('/orders') }">
                    <el-icon><Document /></el-icon>
                  </div>
                </template>
                <div class="popover-menu">
                  <div class="popover-item" @click="$router.push('/orders/my-rentals')">
                    <el-icon><ShoppingCart /></el-icon> <span>我的租赁</span>
                  </div>
                  <div class="popover-item" @click="$router.push('/orders/my-leases')">
                    <el-icon><TrendCharts /></el-icon> <span>我的出租</span>
                  </div>
                  <div class="popover-item" @click="$router.push('/orders/rental-requests')">
                    <el-icon><Bell /></el-icon> <span>收到的申请</span>
                  </div>
                </div>
              </el-popover>

              <el-tooltip content="消息中心" placement="left">
                <div class="floating-item" @click="$router.push('/messages')" :class="{ active: $route.path === '/messages' }">
                  <el-badge :value="unreadCount" :hidden="unreadCount === 0" class="floating-badge">
                    <el-icon><ChatLineRound /></el-icon>
                  </el-badge>
                </div>
              </el-tooltip>

              <el-tooltip content="个人中心" placement="left">
                <div class="floating-item" @click="$router.push('/profile')" :class="{ active: $route.path === '/profile' }">
                  <el-icon><User /></el-icon>
                </div>
              </el-tooltip>
            </template>
          </template>

          <div class="floating-divider"></div>

          <el-tooltip content="回到顶部" placement="left">
            <div class="floating-item back-to-top" @click="scrollToTop">
              <el-icon><ArrowUp /></el-icon>
            </div>
          </el-tooltip>
        </div>
      </div>
    </el-container>

    <!-- 底部 -->
    <el-footer height="60px" class="footer">
      <div class="footer-content">
        <p>&copy; 2025 智享北航 - 校园闲置资产共享租赁平台</p>
        <p>让闲置物品发挥最大价值 | 构建可持续的校园共享生态</p>
      </div>
    </el-footer>
  </el-container>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Search, ChatLineRound, Plus, User, Document, Goods, House,
  ArrowDown, SwitchButton, ShoppingCart, TrendCharts, Bell, ArrowUp, Opportunity, Avatar, Management
} from '@element-plus/icons-vue'

import { useUserStore } from '@/store/user'
import { useAppStore } from '@/store/app'
import { messageApi } from '@/api'

const router = useRouter()
const userStore = useUserStore()
const appStore = useAppStore()

// 管理员视图开关
const adminView = ref(localStorage.getItem('adminView') === 'true')
const toggleAdminView = () => {
  adminView.value = !adminView.value
  localStorage.setItem('adminView', adminView.value ? 'true' : 'false')
  router.push('/home')
}

// 响应式数据
const searchKeyword = ref('')
const unreadCount = ref(0)

// 方法
const handleSearch = () => {
  if (searchKeyword.value.trim()) {
    router.push({
      path: '/items',
      query: { search: searchKeyword.value.trim() }
    })
  }
}

const goToMessages = () => {
  router.push('/messages')
}

const goToPublish = () => {
  router.push('/publish')
}

const goToLogin = () => {
  router.push('/login')
}

const goToRegister = () => {
  router.push('/register')
}

const scrollToTop = () => {
  window.scrollTo({
    top: 0,
    behavior: 'smooth'
  })
}

const handleUserCommand = async (command) => {
  switch (command) {
    case 'profile':
      router.push('/profile')
      break
    case 'orders':
      router.push('/orders/my-rentals')
      break
    case 'items':
      router.push({ path: '/items', query: { owner: userStore.userId } })
      break
    case 'logout':
      try {
        await ElMessageBox.confirm('确定要退出登录吗？', '提示', {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        })

        userStore.logout()
        ElMessage.success('已退出登录')
        router.push('/home')
      } catch {
        // 用户取消
      }
      break
  }
}

// 获取未读消息数量
const fetchUnreadCount = async () => {
  if (userStore.isLoggedIn && userStore.userInfo?.uid) {
    try {
      const response = await messageApi.getUnreadCount(userStore.userInfo.uid)
      if (response && response.status === 'success') {
        unreadCount.value = response.data.unread_count || 0
      } else {
        unreadCount.value = 0
      }
    } catch (error) {
      console.error('获取未读消息数量失败:', error)
      unreadCount.value = 0
    }
  } else {
    unreadCount.value = 0
  }
}

// 生命周期
onMounted(() => {
  // 初始化分类数据
  appStore.fetchCategories()

  // 获取未读消息数量
  fetchUnreadCount()

  // 监听未读消息刷新事件
  window.addEventListener('refreshUnreadCount', fetchUnreadCount)

  // 定时刷新未读消息数量
  setInterval(fetchUnreadCount, 30000) // 每30秒刷新一次
})

// 清理事件监听器
onUnmounted(() => {
  window.removeEventListener('refreshUnreadCount', fetchUnreadCount)
})
</script>

<style scoped>
.layout-container {
  min-height: 100vh;
}

/* 头部样式 */
.header {
  background: white;
  border-bottom: 1px solid #e4e7ed;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.header-content {
  display: flex;
  align-items: center;
  height: 100%;
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}

.logo-section {
  margin-right: 40px;
}

.logo-link {
  display: flex;
  align-items: center;
  text-decoration: none;
  color: #333;
}

.logo {
  width: 32px;
  height: 32px;
  margin-right: 10px;
}

.title {
  font-size: 20px;
  font-weight: bold;
  color: #409eff;
}

.search-section {
  flex: 1;
  max-width: 500px;
  margin-right: 40px;
}

.search-input {
  width: 100%;
}

.user-section {
  display: flex;
  align-items: center;
  gap: 15px;
}

.nav-button {
  color: #606266;
}

.nav-button:hover {
  color: #409eff;
}

.message-badge {
  margin-right: 5px;
}

.publish-button {
  margin-left: 10px;
}

.user-dropdown {
  margin-left: 10px;
}

.user-info {
  display: flex;
  align-items: center;
  cursor: pointer;
  padding: 8px;
  border-radius: 4px;
  transition: background-color 0.3s;
}

.user-info:hover {
  background-color: #f5f7fa;
}

.username {
  margin: 0 8px;
  color: #606266;
  font-size: 14px;
}

/* 悬浮侧边栏样式 */
.floating-sidebar {
  position: fixed;
  right: 20px;
  top: 50%;
  transform: translateY(-50%);
  z-index: 1000;
}

.floating-menu {
  background: white;
  border-radius: 8px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.15);
  display: flex;
  flex-direction: column;
  padding: 8px 0;
  border: 1px solid #ebeef5;
}

.floating-item {
  width: 48px;
  height: 48px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  color: #606266;
  transition: all 0.3s;
  position: relative;
}

.floating-item:hover {
  color: #409eff;
  background-color: #f5f7fa;
}

.floating-item.active {
  color: #409eff;
  background-color: #ecf5ff;
}

.floating-item .el-icon {
  font-size: 22px;
}

.floating-divider {
  height: 1px;
  background-color: #ebeef5;
  margin: 4px 8px;
}

.back-to-top {
  color: #909399;
}

.floating-badge :deep(.el-badge__content) {
  top: 10px;
  right: 10px;
}

/* Popover 样式 */
.popover-menu {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.popover-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 12px;
  cursor: pointer;
  border-radius: 4px;
  transition: background-color 0.3s;
  color: #606266;
  font-size: 14px;
}

.popover-item:hover {
  background-color: #f5f7fa;
  color: #409eff;
}

.popover-item .el-icon {
  font-size: 16px;
}

/* 主内容区域 */
.main-content {
  background: #f5f5f5;
  padding: 20px;
  min-height: calc(100vh - 120px);
  width: 100%;
}

/* 底部样式 */
.footer {
  background: #303133;
  color: white;
  text-align: center;
  display: flex;
  align-items: center;
  justify-content: center;
}

.footer-content p {
  margin: 2px 0;
  font-size: 12px;
  line-height: 1.4;
}
</style>