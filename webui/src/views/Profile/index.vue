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
          <el-menu-item index="favorites">
            <el-icon><Star /></el-icon>
            <span>我的收藏</span>
          </el-menu-item>
          <el-menu-item index="messages">
            <el-icon><ChatDotRound /></el-icon>
            <span>消息中心</span>
          </el-menu-item>
          <el-menu-item index="wallet">
            <el-icon><Wallet /></el-icon>
            <span>我的钱包</span>
          </el-menu-item>
          <el-menu-item index="settings">
            <el-icon><Setting /></el-icon>
            <span>账户设置</span>
          </el-menu-item>
        </el-menu>
      </div>

            <!-- 主内容区域 -->
      <div class="profile-content">
        <!-- 调试信息 -->
        <div v-if="true" style="background: #f0f0f0; padding: 10px; margin-bottom: 20px; border-radius: 4px;">
          <p>Debug Info:</p>
          <p>activeTab: {{ activeTab }}</p>
          <p>isLoggedIn: {{ userStore.isLoggedIn }}</p>
          <p>userInfo: {{ JSON.stringify(userInfo) }}</p>
          <p>userStats: {{ JSON.stringify(userStats) }}</p>
        </div>

        <!-- 个人信息 -->
        <div class="content-section">
          <h2 class="section-title">个人信息 (activeTab: {{ activeTab }})</h2>
          
          <!-- 临时测试内容 -->
          <div style="background: #e8f4fd; padding: 20px; border-radius: 8px; margin-bottom: 20px;">
            <h3>测试内容</h3>
            <p>如果你能看到这个蓝色区域，说明个人中心页面正在正常渲染。</p>
            <p>当前活动标签: {{ activeTab }}</p>
            <p>用户登录状态: {{ userStore.isLoggedIn }}</p>
          </div>
          
          <div class="overview-content">
            <!-- 用户统计卡片 -->
            <div class="stats-cards">
              <el-row :gutter="20">
                <el-col :span="6">
                  <div class="stat-card">
                    <div class="stat-icon" style="background: #ecf5ff; color: #409eff;">
                      <el-icon :size="24"><Goods /></el-icon>
                    </div>
                    <div class="stat-info">
                      <div class="stat-number">{{ userStats.itemCount }}</div>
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
                      <div class="stat-text">租赁订单</div>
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

            <!-- 基本信息 -->
            <el-card class="info-card" header="基本信息">
              <el-descriptions :column="2" border>
                <el-descriptions-item label="用户名">
                  {{ userInfo.username }}
                </el-descriptions-item>
                <el-descriptions-item label="邮箱">
                  {{ userInfo.email }}
                </el-descriptions-item>
                <el-descriptions-item label="用户角色">
                  <el-tag :type="getRoleType(userInfo.role)">
                    {{ getRoleText(userInfo.role) }}
                  </el-tag>
                </el-descriptions-item>
                <el-descriptions-item label="注册时间">
                  {{ formatRegistrationDate(userInfo.created_at) || '2024-01-01' }}
                </el-descriptions-item>
                <el-descriptions-item label="信用分">
                  <el-rate 
                    v-model="creditRating" 
                    disabled 
                    show-score 
                    :score-template="userInfo.credit_score + ' 分'"
                  />
                </el-descriptions-item>
                <el-descriptions-item label="智享币">
                  <span class="coin-value">
                    <el-icon><Wallet /></el-icon>
                    {{ userInfo.coin || 0 }} 币
                  </span>
                </el-descriptions-item>
              </el-descriptions>
            </el-card>

            <!-- 最近活动 -->
            <el-card class="info-card" header="最近活动">
              <el-timeline>
                <el-timeline-item
                  v-for="activity in recentActivities"
                  :key="activity.id"
                  :timestamp="activity.time"
                  :type="activity.type"
                >
                  {{ activity.content }}
                </el-timeline-item>
              </el-timeline>
              <el-empty v-if="recentActivities.length === 0" description="暂无最近活动" :image-size="100" />
            </el-card>
          </div>
        </div>

        <!-- 我的物品 -->
        <div v-show="activeTab === 'items'" class="content-section">
          <div class="section-header-with-action">
            <h2 class="section-title">我的物品</h2>
            <el-button type="primary" :icon="Plus" @click="goToPublish">
              发布新物品
            </el-button>
          </div>

          <!-- 物品状态标签 -->
          <el-tabs v-model="itemsTab" class="items-tabs">
            <el-tab-pane label="全部" name="all">
              <span slot="label">
                全部 <el-badge :value="myItems.length" class="tab-badge" />
              </span>
            </el-tab-pane>
            <el-tab-pane label="可租赁" name="available">
              <span slot="label">
                可租赁 <el-badge :value="availableItems.length" type="success" class="tab-badge" />
              </span>
            </el-tab-pane>
            <el-tab-pane label="已租出" name="rented">
              <span slot="label">
                已租出 <el-badge :value="rentedItems.length" type="warning" class="tab-badge" />
              </span>
            </el-tab-pane>
            <el-tab-pane label="已下架" name="offline">
              <span slot="label">
                已下架 <el-badge :value="offlineItems.length" type="info" class="tab-badge" />
              </span>
            </el-tab-pane>
          </el-tabs>

          <!-- 物品列表 -->
          <div v-loading="loadingItems" class="my-items-list">
            <div v-for="item in filteredMyItems" :key="item.iid" class="my-item-card">
              <div class="item-image">
                <img :src="item.images?.[0] || '/placeholder.jpg'" :alt="item.iname" />
                <el-tag class="status-tag" :type="getStatusType(item.status)">
                  {{ getStatusText(item.status) }}
                </el-tag>
              </div>
              
              <div class="item-details">
                <h4>{{ item.iname }}</h4>
                <p class="item-description">{{ item.description }}</p>
                
                <div class="item-meta">
                  <span class="price">¥{{ item.rent_price }}/天</span>
                  <span class="views">
                    <el-icon><View /></el-icon>
                    {{ item.view_count }} 浏览
                  </span>
                  <span class="rents">
                    <el-icon><ShoppingCart /></el-icon>
                    {{ item.rent_count }} 次租赁
                  </span>
                </div>
              </div>
              
              <div class="item-actions">
                <el-button size="small" @click="viewItem(item.iid)">查看</el-button>
                <el-button size="small" @click="editItem(item.iid)">编辑</el-button>
                <el-button 
                  size="small" 
                  :type="item.status === 'available' ? 'warning' : 'success'"
                  @click="toggleItemStatus(item)"
                >
                  {{ item.status === 'available' ? '下架' : '上架' }}
                </el-button>
                <el-button 
                  size="small" 
                  type="danger" 
                  @click="deleteItem(item)"
                >
                  删除
                </el-button>
              </div>
            </div>

            <el-empty 
              v-if="filteredMyItems.length === 0" 
              description="暂无物品" 
              :image-size="120"
            >
              <el-button type="primary" @click="goToPublish">发布第一个物品</el-button>
            </el-empty>
          </div>
        </div>

        <!-- 订单管理 -->
        <div v-show="activeTab === 'orders'" class="content-section">
          <h2 class="section-title">订单管理</h2>

          <!-- 订单状态标签 -->
          <el-tabs v-model="ordersTab" class="orders-tabs">
            <el-tab-pane label="全部订单" name="all">
              <span slot="label">
                全部 <el-badge :value="myOrders.length" class="tab-badge" />
              </span>
            </el-tab-pane>
            <el-tab-pane label="待支付" name="pending">
              <span slot="label">
                待支付 <el-badge :value="pendingOrders.length" type="danger" class="tab-badge" />
              </span>
            </el-tab-pane>
            <el-tab-pane label="进行中" name="active">
              <span slot="label">
                进行中 <el-badge :value="activeOrders.length" type="warning" class="tab-badge" />
              </span>
            </el-tab-pane>
            <el-tab-pane label="已完成" name="completed">
              <span slot="label">
                已完成 <el-badge :value="completedOrders.length" type="success" class="tab-badge" />
              </span>
            </el-tab-pane>
            <el-tab-pane label="已取消" name="cancelled">
              <span slot="label">
                已取消 <el-badge :value="cancelledOrders.length" type="info" class="tab-badge" />
              </span>
            </el-tab-pane>
          </el-tabs>

          <!-- 订单列表 -->
          <div v-loading="loadingOrders" class="orders-list">
            <div v-for="order in filteredOrders" :key="order.oid" class="order-card">
              <div class="order-header">
                <span class="order-no">订单号: {{ order.oid }}</span>
                <el-tag :type="getOrderStatusType(order.status)">
                  {{ getOrderStatusText(order.status) }}
                </el-tag>
              </div>

              <div class="order-content">
                <div class="order-item-info">
                  <img :src="order.item_image || '/placeholder.jpg'" :alt="order.item_name" />
                  <div class="item-info">
                    <h4>{{ order.item_name }}</h4>
                    <p class="owner">出租方: {{ order.owner_name }}</p>
                    <p class="rental-period">
                      租赁期限: {{ formatDate(order.start_date) }} 至 {{ formatDate(order.end_date) }}
                      <span class="days">({{ order.rental_days }}天)</span>
                    </p>
                  </div>
                </div>

                <div class="order-pricing">
                  <div class="price-item">
                    <span>租金</span>
                    <span class="amount">¥{{ order.rent_amount }}</span>
                  </div>
                  <div class="price-item">
                    <span>押金</span>
                    <span class="amount">¥{{ order.deposit_amount }}</span>
                  </div>
                  <div class="price-item total">
                    <span>总计</span>
                    <span class="amount">¥{{ order.total_amount }}</span>
                  </div>
                </div>

                <div class="order-actions">
                  <el-button size="small" @click="viewOrderDetail(order)">查看详情</el-button>
                  <el-button 
                    v-if="order.status === 'pending'" 
                    size="small" 
                    type="primary"
                    @click="payOrder(order)"
                  >
                    立即支付
                  </el-button>
                  <el-button 
                    v-if="order.status === 'pending'" 
                    size="small" 
                    type="danger"
                    @click="cancelOrder(order)"
                  >
                    取消订单
                  </el-button>
                  <el-button 
                    v-if="order.status === 'active'" 
                    size="small" 
                    type="success"
                    @click="completeOrder(order)"
                  >
                    确认归还
                  </el-button>
                  <el-button 
                    v-if="order.status === 'completed' && !order.reviewed" 
                    size="small"
                    @click="reviewOrder(order)"
                  >
                    评价
                  </el-button>
                  <el-button 
                    v-if="order.status === 'active'" 
                    size="small"
                    @click="contactOwner(order)"
                  >
                    联系出租方
                  </el-button>
                </div>
              </div>

              <div class="order-footer">
                <span class="create-time">创建时间: {{ formatDateTime(order.created_at) }}</span>
              </div>
            </div>

            <el-empty 
              v-if="filteredOrders.length === 0" 
              description="暂无订单" 
              :image-size="120"
            >
              <el-button type="primary" @click="goToItems">去租赁物品</el-button>
            </el-empty>
          </div>
        </div>

        <!-- 我的收藏 -->
        <div v-if="activeTab === 'favorites'" class="content-section">
          <h2 class="section-title">我的收藏</h2>
          <!-- 待实现 -->
          <div class="placeholder">收藏内容待实现...</div>
        </div>

        <!-- 消息中心 -->
        <div v-if="activeTab === 'messages'" class="content-section">
          <h2 class="section-title">消息中心</h2>
          <!-- 待实现 -->
          <div class="placeholder">消息中心内容待实现...</div>
        </div>

        <!-- 我的钱包 -->
        <div v-if="activeTab === 'wallet'" class="content-section">
          <h2 class="section-title">我的钱包</h2>
          <!-- 待实现 -->
          <div class="placeholder">钱包内容待实现...</div>
        </div>

        <!-- 账户设置 -->
        <div v-if="activeTab === 'settings'" class="content-section">
          <h2 class="section-title">账户设置</h2>
          <!-- 待实现 -->
          <div class="placeholder">设置内容待实现...</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { 
  User, 
  ShoppingBag, 
  Document, 
  Star, 
  ChatDotRound, 
  Wallet, 
  Setting,
  Plus,
  View,
  ShoppingCart,
  TrendCharts
} from '@element-plus/icons-vue'
import { useUserStore } from '@/store/user'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

// 响应式数据
const activeTab = ref('overview')

// 我的物品相关
const itemsTab = ref('all')
const loadingItems = ref(false)
const myItems = ref([
  {
    iid: 1,
    iname: '索尼微单相机A7III',
    description: '全画幅相机，成色9成新，配有两枚镜头',
    images: ['/placeholder.jpg'],
    rent_price: 150,
    deposit: 3000,
    status: 'available',
    view_count: 128,
    rent_count: 15,
    category: '数码产品',
    created_at: '2024-01-10'
  },
  {
    iid: 2,
    iname: '戴森吹风机HD08',
    description: '高速吹风机，功能正常',
    images: ['/placeholder.jpg'],
    rent_price: 30,
    deposit: 500,
    status: 'rented',
    view_count: 89,
    rent_count: 8,
    category: '家用电器',
    created_at: '2024-01-15'
  },
  {
    iid: 3,
    iname: '露营帐篷3-4人',
    description: '防水帐篷，适合户外露营',
    images: ['/placeholder.jpg'],
    rent_price: 80,
    deposit: 600,
    status: 'offline',
    view_count: 45,
    rent_count: 3,
    category: '运动户外',
    created_at: '2024-02-01'
  }
])

// 我的订单相关
const ordersTab = ref('all')
const loadingOrders = ref(false)
const myOrders = ref([
  {
    oid: 'ORD20240315001',
    item_name: 'MacBook Pro 16寸',
    item_image: '/placeholder.jpg',
    owner_name: '张三',
    start_date: '2024-03-20',
    end_date: '2024-03-27',
    rental_days: 7,
    rent_amount: 700,
    deposit_amount: 5000,
    total_amount: 5700,
    status: 'pending',
    reviewed: false,
    created_at: '2024-03-15 14:30:00'
  },
  {
    oid: 'ORD20240310002',
    item_name: '无人机DJI Air 2S',
    item_image: '/placeholder.jpg',
    owner_name: '李四',
    start_date: '2024-03-12',
    end_date: '2024-03-15',
    rental_days: 3,
    rent_amount: 450,
    deposit_amount: 3000,
    total_amount: 3450,
    status: 'active',
    reviewed: false,
    created_at: '2024-03-10 09:20:00'
  },
  {
    oid: 'ORD20240305003',
    item_name: 'Switch游戏机',
    item_image: '/placeholder.jpg',
    owner_name: '王五',
    start_date: '2024-03-06',
    end_date: '2024-03-09',
    rental_days: 3,
    rent_amount: 150,
    deposit_amount: 1000,
    total_amount: 1150,
    status: 'completed',
    reviewed: true,
    created_at: '2024-03-05 16:45:00'
  }
])

// 近期活动
const recentActivities = ref([])

// 计算属性
const userInfo = computed(() => userStore.userInfo || {})

// 用户统计数据
const userStats = computed(() => ({
  itemsCount: myItems.value.length,
  ordersCount: myOrders.value.length,
  favoritesCount: 12,
  messagesCount: 5
}))

// 物品筛选
const availableItems = computed(() => myItems.value.filter(item => item.status === 'available'))
const rentedItems = computed(() => myItems.value.filter(item => item.status === 'rented'))
const offlineItems = computed(() => myItems.value.filter(item => item.status === 'offline'))

const filteredMyItems = computed(() => {
  if (itemsTab.value === 'all') return myItems.value
  return myItems.value.filter(item => item.status === itemsTab.value)
})

// 订单筛选
const pendingOrders = computed(() => myOrders.value.filter(order => order.status === 'pending'))
const activeOrders = computed(() => myOrders.value.filter(order => order.status === 'active'))
const completedOrders = computed(() => myOrders.value.filter(order => order.status === 'completed'))
const cancelledOrders = computed(() => myOrders.value.filter(order => order.status === 'cancelled'))

const filteredOrders = computed(() => {
  if (ordersTab.value === 'all') return myOrders.value
  return myOrders.value.filter(order => order.status === ordersTab.value)
})

// 辅助方法
const getRoleText = (role) => {
  const roleMap = {
    'student': '学生用户',
    'teacher': '教师用户',
    'admin': '管理员'
  }
  return roleMap[role] || '普通用户'
}

// 物品状态辅助函数
const getStatusType = (status) => {
  const types = {
    'available': 'success',
    'rented': 'warning',
    'offline': 'info'
  }
  return types[status] || ''
}

const getStatusText = (status) => {
  const texts = {
    'available': '可租赁',
    'rented': '已租出',
    'offline': '已下架'
  }
  return texts[status] || status
}

// 订单状态辅助函数
const getOrderStatusType = (status) => {
  const types = {
    'pending': 'danger',
    'active': 'warning',
    'completed': 'success',
    'cancelled': 'info'
  }
  return types[status] || ''
}

const getOrderStatusText = (status) => {
  const texts = {
    'pending': '待支付',
    'active': '进行中',
    'completed': '已完成',
    'cancelled': '已取消'
  }
  return texts[status] || status
}

// 日期格式化
const formatDate = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return `${date.getMonth() + 1}月${date.getDate()}日`
}

const formatDateTime = (dateTimeStr) => {
  if (!dateTimeStr) return ''
  return dateTimeStr.replace('T', ' ').substring(0, 16)
}

const formatRegistrationDate = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  return `${year}-${month}-${day}`
}

// 物品相关操作
const goToPublish = () => {
  router.push('/publish')
}

const viewItem = (iid) => {
  router.push(`/item/${iid}`)
}

const editItem = (iid) => {
  router.push(`/publish?edit=${iid}`)
}

const toggleItemStatus = async (item) => {
  try {
    const action = item.status === 'available' ? '下架' : '上架'
    await ElMessageBox.confirm(`确定要${action}该物品吗?`, '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    // 这里应该调用API
    item.status = item.status === 'available' ? 'offline' : 'available'
    ElMessage.success(`${action}成功`)
  } catch {
    // 用户取消
  }
}

const deleteItem = async (item) => {
  try {
    await ElMessageBox.confirm('确定要删除该物品吗? 此操作不可恢复。', '警告', {
      confirmButtonText: '确定删除',
      cancelButtonText: '取消',
      type: 'error'
    })
    
    // 这里应该调用API
    const index = myItems.value.findIndex(i => i.iid === item.iid)
    if (index > -1) {
      myItems.value.splice(index, 1)
    }
    ElMessage.success('删除成功')
  } catch {
    // 用户取消
  }
}

// 订单相关操作
const goToItems = () => {
  router.push('/items')
}

const viewOrderDetail = (order) => {
  ElMessage.info(`查看订单详情: ${order.oid}`)
  // 可以打开一个对话框或跳转到订单详情页
}

const payOrder = async (order) => {
  try {
    await ElMessageBox.confirm(`确定支付 ¥${order.total_amount} 吗?`, '支付确认', {
      confirmButtonText: '确认支付',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    // 这里应该调用支付API
    order.status = 'active'
    ElMessage.success('支付成功')
  } catch {
    // 用户取消
  }
}

const cancelOrder = async (order) => {
  try {
    await ElMessageBox.confirm('确定要取消该订单吗?', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '再想想',
      type: 'warning'
    })
    
    // 这里应该调用API
    order.status = 'cancelled'
    ElMessage.success('订单已取消')
  } catch {
    // 用户取消
  }
}

const completeOrder = async (order) => {
  try {
    await ElMessageBox.confirm('确认已归还物品并完成订单吗?', '提示', {
      confirmButtonText: '确认完成',
      cancelButtonText: '取消',
      type: 'success'
    })
    
    // 这里应该调用API
    order.status = 'completed'
    ElMessage.success('订单已完成，押金将在3个工作日内退回')
  } catch {
    // 用户取消
  }
}

const reviewOrder = (order) => {
  ElMessage.info(`打开评价页面: ${order.oid}`)
  // 可以打开评价对话框
}

const contactOwner = (order) => {
  ElMessage.info(`联系出租方: ${order.owner_name}`)
  // 可以跳转到消息页面或打开聊天窗口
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
  console.log('localStorage smartshare-user:', localStorage.getItem('smartshare-user'))
  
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

.placeholder {
  padding: 60px 20px;
  text-align: center;
  color: #909399;
  font-size: 14px;
}

/* 概览页面样式 */
.stats-grid {
  margin-bottom: 24px;
}

.stat-card {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border-radius: 12px;
  padding: 20px;
  text-align: center;
  transition: transform 0.3s ease;
  cursor: pointer;
}

.stat-card:hover {
  transform: translateY(-4px);
}

.stat-card:nth-child(1) {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.stat-card:nth-child(2) {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
}

.stat-card:nth-child(3) {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
}

.stat-card:nth-child(4) {
  background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
}

.stat-card .el-icon {
  font-size: 32px;
  margin-bottom: 12px;
}

.stat-number {
  font-size: 28px;
  font-weight: bold;
  margin: 8px 0;
}

.stat-text {
  font-size: 14px;
  opacity: 0.9;
}

/* 我的物品样式 */
.section-header-with-action {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding-bottom: 12px;
  border-bottom: 2px solid #f0f0f0;
}

.section-header-with-action .section-title {
  margin: 0;
  padding: 0;
  border: none;
}

.items-tabs,
.orders-tabs {
  margin-bottom: 20px;
}

.tab-badge {
  margin-left: 8px;
}

.my-items-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.my-item-card {
  display: flex;
  background: #f9f9f9;
  border-radius: 12px;
  padding: 16px;
  gap: 16px;
  transition: all 0.3s ease;
}

.my-item-card:hover {
  background: #f5f7fa;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
}

.my-item-card .item-image {
  position: relative;
  width: 120px;
  height: 120px;
  flex-shrink: 0;
  border-radius: 8px;
  overflow: hidden;
}

.my-item-card .item-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.my-item-card .status-tag {
  position: absolute;
  top: 8px;
  right: 8px;
}

.my-item-card .item-details {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.my-item-card .item-details h4 {
  margin: 0 0 8px 0;
  font-size: 16px;
  color: #303133;
}

.my-item-card .item-description {
  margin: 0 0 12px 0;
  font-size: 14px;
  color: #606266;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  line-clamp: 2;
  overflow: hidden;
}

.my-item-card .item-meta {
  display: flex;
  gap: 16px;
  align-items: center;
  font-size: 14px;
}

.my-item-card .item-meta .price {
  color: #f56c6c;
  font-weight: bold;
  font-size: 16px;
}

.my-item-card .item-meta .views,
.my-item-card .item-meta .rents {
  color: #909399;
  display: flex;
  align-items: center;
  gap: 4px;
}

.my-item-card .item-actions {
  display: flex;
  flex-direction: column;
  gap: 8px;
  justify-content: center;
}

/* 订单管理样式 */
.orders-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.order-card {
  background: #f9f9f9;
  border-radius: 12px;
  padding: 16px;
  transition: all 0.3s ease;
}

.order-card:hover {
  background: #f5f7fa;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
}

.order-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  padding-bottom: 12px;
  border-bottom: 1px solid #e4e7ed;
}

.order-no {
  font-size: 14px;
  color: #606266;
  font-weight: 500;
}

.order-content {
  display: grid;
  grid-template-columns: 2fr 1fr auto;
  gap: 20px;
  align-items: center;
}

.order-item-info {
  display: flex;
  gap: 12px;
}

.order-item-info img {
  width: 100px;
  height: 100px;
  border-radius: 8px;
  object-fit: cover;
  flex-shrink: 0;
}

.order-item-info .item-info h4 {
  margin: 0 0 8px 0;
  font-size: 16px;
  color: #303133;
}

.order-item-info .item-info p {
  margin: 4px 0;
  font-size: 13px;
  color: #909399;
}

.order-item-info .rental-period {
  color: #606266 !important;
}

.order-item-info .rental-period .days {
  color: #409eff;
  font-weight: 500;
}

.order-pricing {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.order-pricing .price-item {
  display: flex;
  justify-content: space-between;
  font-size: 14px;
  color: #606266;
}

.order-pricing .price-item.total {
  padding-top: 8px;
  border-top: 1px solid #e4e7ed;
  font-weight: bold;
  color: #303133;
}

.order-pricing .amount {
  color: #f56c6c;
  font-weight: 500;
}

.order-pricing .total .amount {
  font-size: 16px;
  font-weight: bold;
}

.order-actions {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.order-footer {
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid #e4e7ed;
  font-size: 12px;
  color: #909399;
}

/* 响应式设计 */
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

  .my-item-card {
    flex-direction: column;
  }

  .my-item-card .item-image {
    width: 100%;
    height: 200px;
  }

  .my-item-card .item-actions {
    flex-direction: row;
    flex-wrap: wrap;
  }

  .order-content {
    grid-template-columns: 1fr;
    gap: 16px;
  }

  .order-item-info {
    flex-direction: column;
  }

  .order-item-info img {
    width: 100%;
    height: 200px;
  }

  .order-actions {
    flex-direction: row;
    flex-wrap: wrap;
  }
}
</style>