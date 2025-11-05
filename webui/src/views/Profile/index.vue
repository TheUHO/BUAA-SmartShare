<template>
  <div class="profile-page">
    <div class="profile-container">
      <!-- 侧边导航 -->
      <div class="profile-sidebar">
        <div class="user-card">
          <el-avatar :size="80" :src="userInfo.avatar_url">
            {{ userInfo.username?.charAt(0).toUpperCase() }}
          </el-avatar>
          <h3>{{ userInfo.username }}</h3>
          <p class="user-role">{{ getRoleText(userInfo.role) }}</p>
          <div class="user-stats">
            <div class="stat-item">
              <span class="stat-value">
                <el-icon style="color: #f39c12; margin-right: 4px;"><Star /></el-icon>
                {{ userInfo.credit_score || 100 }}
              </span>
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
              <!-- 头像上传区域 -->
              <div class="avatar-section" style="background: #f8f9fa; border: 1px solid #e4e7ed; padding: 20px; margin-bottom: 20px; border-radius: 8px;">
                <h4 style="margin: 0 0 16px 0; color: #303133; font-size: 16px;">个人头像</h4>
                <div class="avatar-upload-container" style="display: flex; align-items: center; gap: 20px;">
                  <div style="position: relative;">
                    <el-avatar 
                      :size="100" 
                      :src="avatarPreview || userInfo.avatar_url" 
                      class="avatar-preview"
                      style="border: 2px solid #e4e7ed;"
                    >
                      {{ userInfo.username?.charAt(0).toUpperCase() }}
                    </el-avatar>
                    <!-- 预览标识 -->
                    <div v-if="avatarPreview" style="position: absolute; top: -5px; right: -5px; background: #409eff; color: white; border-radius: 50%; padding: 2px 6px; font-size: 12px;">
                      预览
                    </div>
                  </div>
                  <div class="upload-controls" style="flex: 1;">
                    <el-upload
                      ref="avatarUploader"
                      action=""
                      :auto-upload="false"
                      :show-file-list="false"
                      :on-change="handleAvatarChange"
                      accept="image/*"
                    >
                      <el-button type="primary" size="default">
                        <el-icon><Upload /></el-icon>
                        选择新头像
                      </el-button>
                    </el-upload>
                    <div v-if="avatarFile" style="display: flex; gap: 10px; margin-top: 10px;">
                      <el-button 
                        type="success" 
                        size="default"
                        :loading="uploading"
                        @click="uploadAvatar"
                      >
                        <el-icon v-if="!uploading"><Upload /></el-icon>
                        {{ uploading ? '上传中...' : '确认上传' }}
                      </el-button>
                      <el-button 
                        type="info" 
                        size="default"
                        @click="cancelAvatarUpload"
                        :disabled="uploading"
                      >
                        取消
                      </el-button>
                    </div>
                    <p style="margin: 12px 0 0 0; font-size: 12px; color: #909399;">
                      支持 JPG、PNG 格式，文件大小不超过 2MB
                    </p>
                  </div>
                </div>
              </div>
              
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
                  {{ formatRegistrationDate(userInfo.created_at) }}
                </el-descriptions-item>
                <el-descriptions-item label="信用分">
                  <el-rate 
                    :value="Math.round((userInfo.credit_score || 100) / 20)" 
                    disabled 
                    show-score 
                    :score-template="(userInfo.credit_score || 100) + ' 分'"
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
            <el-tab-pane label="已下架" name="under_maintenance">
              <span slot="label">
                已下架 <el-badge :value="underMaintenanceItems.length" type="info" class="tab-badge" />
              </span>
            </el-tab-pane>
          </el-tabs>

          <!-- 物品列表 -->
          <div v-loading="loadingItems" class="my-items-list">
            <div v-for="item in filteredMyItems" :key="item.iid" class="my-item-card">
              <div class="item-image">
                <img :src="item.image_urls?.[0] || '/placeholder.jpg'" :alt="item.title" />
                <el-tag class="status-tag" :type="getStatusType(item.status)">
                  {{ getStatusText(item.status) }}
                </el-tag>
              </div>
              
              <div class="item-details">
                <h4>{{ item.title }}</h4>
                <p class="item-description">{{ item.description }}</p>
                
                <div class="item-meta">
                  <span class="price">¥{{ item.daily_rent }}/天</span>
                  <span class="views">
                    <el-icon><View /></el-icon>
                    {{ item.view_count || 0 }} 浏览
                  </span>
                  <span class="rents">
                    <el-icon><ShoppingCart /></el-icon>
                    {{ item.rent_count || 0 }} 次租赁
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
  TrendCharts,
  Upload,
  Goods
} from '@element-plus/icons-vue'
import { useUserStore } from '@/store/user'
import { uploadApi, userApi, itemApi, orderApi } from '@/api'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

// 响应式数据
const activeTab = ref('overview')

// 头像上传相关
const avatarFile = ref(null)
const avatarPreview = ref(null) // 预览URL
const uploading = ref(false)
const avatarUploader = ref(null)

// 我的物品相关
const itemsTab = ref('all')
const loadingItems = ref(false)
const myItems = ref([])

// 加载我的物品数据
const loadMyItems = async () => {
  try {
    if (!userStore.userInfo?.uid) return
    
    loadingItems.value = true
    const response = await itemApi.getItemsByUser(userStore.userInfo.uid)
    myItems.value = response.data || []
  } catch (error) {
    console.error('加载我的物品失败:', error)
    ElMessage.error('加载物品数据失败')
    myItems.value = []
  } finally {
    loadingItems.value = false
  }
}

// 我的订单相关
const ordersTab = ref('all')
const loadingOrders = ref(false)
const myOrders = ref([])

// 加载我的订单数据
const loadMyOrders = async () => {
  try {
    if (!userStore.userInfo?.uid) return
    
    loadingOrders.value = true
    const response = await orderApi.getUserOrders(userStore.userInfo.uid)
    myOrders.value = response.data || []
  } catch (error) {
    console.error('加载我的订单失败:', error)
    ElMessage.error('加载订单数据失败')
    myOrders.value = []
  } finally {
    loadingOrders.value = false
  }
}

// 近期活动
const recentActivities = ref([])

// 计算属性
const userInfo = computed(() => userStore.userInfo || {})

// 用户统计数据
const userStats = computed(() => ({
  itemCount: myItems.value.length || 0,
  ordersCount: myOrders.value.length || 3,
  favoritesCount: 12,
  messagesCount: 5
}))

// 物品筛选
const availableItems = computed(() => myItems.value.filter(item => item.status === 'available'))
const rentedItems = computed(() => myItems.value.filter(item => item.status === 'rented'))
const underMaintenanceItems = computed(() => myItems.value.filter(item => item.status === 'under_maintenance'))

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

const getRoleType = (role) => {
  const typeMap = {
    'student': 'primary',
    'teacher': 'success',
    'admin': 'danger'
  }
  return typeMap[role] || 'info'
}

// 物品状态辅助函数
const getStatusType = (status) => {
  if (!status) return 'info'
  const types = {
    'available': 'success',
    'rented': 'warning',
    'under_maintenance': 'info'
  }
  return types[status] || 'info'
}

const getStatusText = (status) => {
  if (!status) return '未知状态'
  const texts = {
    'available': '可租赁',
    'rented': '已租出',
    'under_maintenance': '已下架'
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

// 头像上传相关函数
const handleAvatarChange = (file) => {
  // 验证文件类型
  const isImage = file.raw.type.startsWith('image/')
  if (!isImage) {
    ElMessage.error('只能上传图片文件!')
    return false
  }
  
  // 验证文件大小 (2MB)
  const isLt2M = file.raw.size / 1024 / 1024 < 2
  if (!isLt2M) {
    ElMessage.error('图片大小不能超过 2MB!')
    return false
  }
  
  avatarFile.value = file.raw
  
  // 生成预览URL
  const reader = new FileReader()
  reader.onload = (e) => {
    avatarPreview.value = e.target.result
  }
  reader.readAsDataURL(file.raw)
  
  ElMessage.success('图片选择成功，点击确认上传按钮保存')
}

// 取消上传，恢复原头像
const cancelAvatarUpload = () => {
  avatarFile.value = null
  avatarPreview.value = null
  ElMessage.info('已取消头像更改')
}

const uploadAvatar = async () => {
  if (!avatarFile.value) {
    ElMessage.warning('请先选择图片')
    return
  }
  
  try {
    uploading.value = true
    
    // 使用 fetch 直接上传，避免 axios 拦截器的问题
    const formData = new FormData()
    formData.append('image', avatarFile.value)
    
    console.log('开始上传文件:', avatarFile.value)
    
    const uploadResponse = await fetch('/api/upload/image/', {
      method: 'POST',
      body: formData,
      // 不设置 Content-Type，让浏览器自动设置正确的边界
    })
    
    console.log('上传响应状态:', uploadResponse.status)
    
    if (!uploadResponse.ok) {
      const errorText = await uploadResponse.text()
      console.error('上传失败响应:', errorText)
      throw new Error(`HTTP ${uploadResponse.status}: ${errorText}`)
    }
    
    const uploadResult = await uploadResponse.json()
    console.log('上传响应数据:', uploadResult)
    
    // 检查上传响应的格式
    let imageUrl = null
    if (uploadResult && uploadResult.data && uploadResult.data.url) {
      imageUrl = uploadResult.data.url
    } else if (uploadResult && uploadResult.url) {
      imageUrl = uploadResult.url
    }
    
    if (imageUrl) {
      // 使用 fetch 直接调用更新用户API，避免axios拦截器问题
      const updateResponse = await fetch(`/api/users/${userStore.userInfo.uid}/update/`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          avatar_url: imageUrl
        })
      })
      
      console.log('更新响应状态:', updateResponse.status)
      
      if (updateResponse.ok) {
        const updateResult = await updateResponse.json()
        console.log('更新响应数据:', updateResult)
        
        // 更新本地用户信息
        userStore.updateUserInfo({ avatar_url: imageUrl })
        
        // 恢复预览状态
        avatarPreview.value = null
        avatarFile.value = null
        ElMessage.success('头像上传成功!')
      } else {
        const errorText = await updateResponse.text()
        console.error('更新用户信息失败:', errorText)
        ElMessage.error('更新用户信息失败')
      }
    } else {
      ElMessage.error('图片上传失败：无法获取图片URL')
    }
  } catch (error) {
    console.error('头像上传失败:', error)
    ElMessage.error('头像上传失败: ' + (error.message || '未知错误'))
  } finally {
    uploading.value = false
  }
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
    
    // 调用API更新状态
    const newStatus = item.status === 'available' ? 'under_maintenance' : 'available'
    await itemApi.updateItem(item.iid, { status: newStatus })
    
    // 更新前端状态
    item.status = newStatus
    ElMessage.success(`${action}成功`)
  } catch (error) {
    if (error === 'cancel') {
      return // 用户取消
    }
    console.error('切换物品状态失败:', error)
    ElMessage.error('操作失败，请重试')
  }
}

const deleteItem = async (item) => {
  try {
    await ElMessageBox.confirm('确定要删除该物品吗? 此操作不可恢复。', '警告', {
      confirmButtonText: '确定删除',
      cancelButtonText: '取消',
      type: 'error'
    })
    
    // 调用API删除物品
    await itemApi.deleteItem(item.iid)
    
    // 从前端列表中移除
    const index = myItems.value.findIndex(i => i.iid === item.iid)
    if (index > -1) {
      myItems.value.splice(index, 1)
    }
    ElMessage.success('删除成功')
  } catch (error) {
    if (error === 'cancel') {
      return // 用户取消
    }
    console.error('删除物品失败:', error)
    ElMessage.error('删除失败，请重试')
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
    
    // 调用API取消订单
    await orderApi.cancelOrder(order.oid)
    
    // 更新前端状态
    order.status = 'cancelled'
    ElMessage.success('订单已取消')
  } catch (error) {
    if (error === 'cancel') {
      return // 用户取消
    }
    console.error('取消订单失败:', error)
    ElMessage.error('取消订单失败，请重试')
  }
}

const completeOrder = async (order) => {
  try {
    await ElMessageBox.confirm('确认已归还物品并完成订单吗?', '提示', {
      confirmButtonText: '确认完成',
      cancelButtonText: '取消',
      type: 'success'
    })
    
    // 调用API完成订单
    await orderApi.completeReturn(order.oid)
    
    // 更新前端状态
    order.status = 'completed'
    ElMessage.success('订单已完成，押金将在3个工作日内退回')
  } catch (error) {
    if (error === 'cancel') {
      return // 用户取消
    }
    console.error('完成订单失败:', error)
    ElMessage.error('完成订单失败，请重试')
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
  
  // 加载数据
  loadMyItems()
  loadMyOrders()
  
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

.info-card {
  margin-bottom: 30px;
}

.stats-cards {
  margin-bottom: 30px;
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
  background: #fff;
  border: 1px solid #ebeef5;
  border-radius: 8px;
  padding: 20px;
  text-align: center;
  transition: box-shadow 0.3s ease;
  cursor: pointer;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  display: flex;
  flex-direction: column;
  align-items: center;
  min-height: 120px;
  justify-content: center;
}

.stat-card:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.stat-card:nth-child(1) {
  background: #fff;
}

.stat-card:nth-child(2) {
  background: #fff;
}

.stat-card:nth-child(3) {
  background: #fff;
}

.stat-card:nth-child(4) {
  background: #fff;
}

.stat-card .el-icon {
  font-size: 32px;
  margin-bottom: 12px;
}

.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 12px;
}

.stat-info {
  text-align: center;
}

.stat-number {
  font-size: 28px;
  font-weight: bold;
  margin: 8px 0;
  color: #303133;
}

.stat-text {
  font-size: 14px;
  color: #606266;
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

/* 头像上传样式 */
.avatar-section {
  margin-bottom: 24px;
  padding-bottom: 24px;
  border-bottom: 1px solid #e4e7ed;
}

.avatar-section h4 {
  margin: 0 0 16px 0;
  color: #303133;
  font-size: 14px;
  font-weight: 500;
}

.avatar-upload-container {
  display: flex;
  align-items: center;
  gap: 20px;
}

.avatar-preview {
  border: 2px solid #e4e7ed;
  transition: border-color 0.3s;
}

.avatar-preview:hover {
  border-color: #409eff;
}

.upload-controls {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.upload-controls .el-button {
  width: 120px;
}
</style>