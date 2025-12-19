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
    <el-container>
      <!-- 侧边导航 -->
      <el-aside :width="sidebarWidth" class="sidebar">
        <el-menu
          :default-active="$route.path"
          class="sidebar-menu"
          :collapse="appStore.sidebarCollapsed"
          router
        >
          <el-menu-item index="/home">
            <el-icon><House /></el-icon>
            <template #title>首页</template>
          </el-menu-item>

          <el-menu-item index="/items">
            <el-icon><Goods /></el-icon>
            <template #title>物品列表</template>
          </el-menu-item>

          <!-- 订单相关菜单组 -->
          <el-sub-menu index="orders-group" v-if="userStore.isLoggedIn">
            <template #title>
              <el-icon><Document /></el-icon>
              <span>订单管理</span>
            </template>
            <el-menu-item index="/orders/my-rentals">
              <el-icon><ShoppingCart /></el-icon>
              <template #title>我的租赁</template>
            </el-menu-item>
            <el-menu-item index="/orders/my-leases">
              <el-icon><TrendCharts /></el-icon>
              <template #title>我的出租</template>
            </el-menu-item>
            <el-menu-item index="/orders/rental-requests">
              <el-icon><Bell /></el-icon>
              <template #title>收到的申请</template>
            </el-menu-item>
          </el-sub-menu>

          <el-menu-item index="/messages" v-if="userStore.isLoggedIn">
            <el-icon><ChatLineRound /></el-icon>
            <template #title>消息中心</template>
          </el-menu-item>

          <!-- 管理员专用菜单 -->
          <el-menu-item index="/admin/notifications" v-if="userStore.isLoggedIn && userStore.role === 'admin'">
            <el-icon><Bell /></el-icon>
            <template #title>发布通知</template>
          </el-menu-item>

          <el-menu-item index="/profile" v-if="userStore.isLoggedIn">
            <el-icon><User /></el-icon>
            <template #title>个人中心</template>
          </el-menu-item>
        </el-menu>

        <!-- 折叠按钮 -->
        <div class="collapse-button">
          <el-button
            link
            :icon="appStore.sidebarCollapsed ? Expand : Fold"
            @click="toggleSidebar"
          />
        </div>
      </el-aside>

      <!-- 主要内容区域 -->
      <el-main class="main-content">
        <router-view />
      </el-main>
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
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Search, ChatLineRound, Plus, User, Document, Goods, House,
  ArrowDown, SwitchButton, Expand, Fold, ShoppingCart, TrendCharts, Bell
} from '@element-plus/icons-vue'

import { useUserStore } from '@/store/user'
import { useAppStore } from '@/store/app'
import { messageApi } from '@/api'

const router = useRouter()
const userStore = useUserStore()
const appStore = useAppStore()

// 响应式数据
const searchKeyword = ref('')
const unreadCount = ref(0)

// 计算属性
const sidebarWidth = computed(() => {
  return appStore.sidebarCollapsed ? '64px' : '200px'
})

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

const toggleSidebar = () => {
  appStore.toggleSidebar()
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

/* 侧边栏样式 */
.sidebar {
  background: white;
  border-right: 1px solid #e4e7ed;
  transition: width 0.3s;
  position: relative;
  overflow: hidden !important;
}

.sidebar-menu {
  border-right: none;
  height: calc(100vh - 120px);
  overflow-x: hidden;
  overflow-y: auto;
}

/* 隐藏滚动条 */
.sidebar-menu::-webkit-scrollbar {
  width: 0;
  display: none;
}

.sidebar-menu:not(.el-menu--collapse) {
  width: 200px;
}

/* 隐藏折叠时的横向滚动条 */
.el-menu--collapse {
  width: 64px;
  overflow: hidden;
}

.collapse-button {
  position: absolute;
  bottom: 20px;
  left: 0;
  width: 100%;
  display: flex;
  justify-content: center;
  align-items: center;
}

/* 主内容区域 */
.main-content {
  background: #f5f5f5;
  padding: 20px;
  min-height: calc(100vh - 120px);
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