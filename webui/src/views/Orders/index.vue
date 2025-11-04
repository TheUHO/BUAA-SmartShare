<template>
  <div class="orders-page">
    <div class="page-header">
      <h1>我的订单</h1>
      <p>管理您的租赁订单</p>
    </div>

    <el-tabs v-model="activeTab" class="orders-tabs" @tab-change="handleTabChange">
      <el-tab-pane label="全部订单" name="all" />
      <el-tab-pane label="待确认" name="pending" />
      <el-tab-pane label="已确认" name="confirmed" />
      <el-tab-pane label="进行中" name="in_progress" />
      <el-tab-pane label="已完成" name="completed" />
      <el-tab-pane label="已取消" name="cancelled" />
    </el-tabs>

    <div class="orders-list" v-loading="loading">
      <div v-for="order in filteredOrders" :key="order.oid" class="order-card">
        <div class="order-header">
          <span class="order-no">订单号: {{ order.oid }}</span>
          <div class="header-right">
            <el-tag :type="getStatusType(order.status)">{{ getStatusText(order.status) }}</el-tag>
            <span class="order-date">{{ formatDate(order.created_at) }}</span>
          </div>
        </div>
        
        <div class="order-content">
          <img 
            :src="order.item_image || '/src/assets/images/item-placeholder.jpg'" 
            :alt="order.item_title" 
            class="item-image"
          />
          <div class="order-info">
            <h3 class="item-title">{{ order.item_title }}</h3>
            <p class="rental-period">
              <el-icon><Calendar /></el-icon>
              租期: {{ formatDate(order.start_time) }} 至 {{ formatDate(order.end_time) }}
            </p>
            <p class="rental-details">
              <span>日租金: ¥{{ parseFloat(order.daily_rent || 0).toFixed(2) }}</span>
              <span>押金: ¥{{ parseFloat(order.deposit || 0).toFixed(2) }}</span>
              <span>总金额: ¥{{ (parseFloat(order.total_rent || 0) + parseFloat(order.deposit || 0)).toFixed(2) }}</span>
            </p>
            <p class="owner-info" v-if="order.owner_username">
              出租方: {{ order.owner_username }}
            </p>
            <p class="remark" v-if="order.remark">
              备注: {{ order.remark }}
            </p>
          </div>
          
          <div class="order-actions">
            <el-button 
              v-if="order.status === 'pending' && order.renter_uid === userStore.userInfo?.uid" 
              type="danger" 
              size="small"
              :loading="processingOrders.has(order.oid)"
              @click="handleCancelOrder(order.oid)"
            >
              取消订单
            </el-button>
            
            <el-button 
              v-if="order.status === 'pending' && order.owner_uid === userStore.userInfo?.uid" 
              type="primary" 
              size="small"
              :loading="processingOrders.has(order.oid)"
              @click="handleConfirmOrder(order.oid)"
            >
              确认租出
            </el-button>
            
            <el-button 
              v-if="order.status === 'confirmed'" 
              type="success" 
              size="small"
              :loading="processingOrders.has(order.oid)"
              @click="handleStartRental(order.oid)"
            >
              开始租用
            </el-button>
            
            <!-- 显示自动开始倒计时 -->
            <div 
              v-if="order.status === 'confirmed'" 
              class="auto-start-tip"
            >
              <el-icon><Clock /></el-icon>
              {{ formatTimeUntilStart(order.start_time) }}
            </div>
            
            <el-button 
              v-if="order.status === 'in_progress'" 
              type="warning" 
              size="small"
              :loading="processingOrders.has(order.oid)"
              @click="handleCompleteReturn(order.oid)"
            >
              完成归还
            </el-button>
            
            <el-button 
              size="small"
              @click="viewOrderDetail(order.oid)"
            >
              查看详情
            </el-button>
          </div>
        </div>
      </div>

      <el-empty v-if="!loading && filteredOrders.length === 0" description="暂无订单" />
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Calendar, Clock } from '@element-plus/icons-vue'
import { orderApi } from '@/api'
import { useUserStore } from '@/store/user'

const userStore = useUserStore()
const router = useRouter()

// 响应式数据
const activeTab = ref('all')
const loading = ref(false)
const orders = ref([])
const processingOrders = ref(new Set()) // 跟踪正在处理的订单
let statusCheckTimer = null // 定时器用于检查状态

// 计算属性
const filteredOrders = computed(() => {
  if (activeTab.value === 'all') {
    return orders.value
  }
  return orders.value.filter(order => order.status === activeTab.value)
})

// 方法
// 格式化日期
const formatDate = (dateString) => {
  if (!dateString) return ''
  return new Date(dateString).toLocaleDateString('zh-CN')
}

// 格式化倒计时显示
const formatTimeUntilStart = (startTime) => {
  const now = new Date()
  const start = new Date(startTime)
  const diff = start.getTime() - now.getTime()
  
  if (diff <= 0) {
    return '即将自动开始'
  }
  
  const hours = Math.floor(diff / (1000 * 60 * 60))
  const minutes = Math.floor((diff % (1000 * 60 * 60)) / (1000 * 60))
  
  if (hours > 24) {
    const days = Math.floor(hours / 24)
    return `${days}天后自动开始`
  } else if (hours > 0) {
    return `${hours}小时${minutes}分钟后自动开始`
  } else {
    return `${minutes}分钟后自动开始`
  }
}

const getStatusType = (status) => {
  const statusMap = {
    pending: 'warning',
    confirmed: 'primary',
    in_progress: 'success',
    completed: 'info',
    cancelled: 'danger',
    dispute: 'danger'
  }
  return statusMap[status] || 'info'
}

const getStatusText = (status) => {
  const statusMap = {
    pending: '待确认',
    confirmed: '已确认',
    in_progress: '进行中',
    completed: '已完成',
    cancelled: '已取消',
    dispute: '争议中'
  }
  return statusMap[status] || status
}

// 加载订单数据
const loadOrders = async (silent = false) => {
  try {
    if (!silent) {
      loading.value = true
    }
    
    // 如果用户未登录，显示提示
    if (!userStore.isLoggedIn) {
      if (!silent) {
        ElMessage.warning('请先登录')
      }
      return
    }

    const response = await orderApi.getUserOrders(userStore.userInfo.uid)
    
    if (response.status === 'success') {
      orders.value = response.data || []
      // 只在首次加载时显示成功消息
      if (!silent) {
        ElMessage.success(`加载了 ${orders.value.length} 个订单`)
      }
      
      // 加载完成后检查是否有需要自动更新的订单状态
      setTimeout(async () => {
        const hasUpdates = await checkAndUpdateOrderStatus()
        if (hasUpdates && !silent) {
          ElMessage.info('已自动更新到期订单状态')
        }
      }, 100)
    } else {
      if (!silent) {
        ElMessage.warning('加载订单失败，使用模拟数据')
      }
      // 模拟数据
      orders.value = [
        {
          oid: 'ORD001',
          iid: 1,
          item_title: 'MacBook Pro 16寸',
          item_image: '',
          renter_uid: userStore.userInfo?.uid,
          owner_uid: 1,
          owner_username: 'admin',
          start_time: '2024-11-05',
          end_time: '2024-11-12',
          daily_rent: 100,
          deposit: 1000,
          total_rent: 700,
          status: 'pending',
          remark: '需要用于学习项目开发',
          created_at: '2024-11-04T10:00:00'
        }
      ]
    }
  } catch (error) {
    console.error('加载订单失败:', error)
    if (!silent) {
      ElMessage.error('加载订单失败')
    }
  } finally {
    if (!silent) {
      loading.value = false
    }
  }
}

// 本地更新订单状态，避免重新加载
const updateOrderStatusLocally = (oid, newStatus) => {
  const orderIndex = orders.value.findIndex(order => order.oid === oid)
  if (orderIndex !== -1) {
    orders.value[orderIndex].status = newStatus
  }
}

// 检查并自动更新订单状态
const checkAndUpdateOrderStatus = async () => {
  const now = new Date()
  let hasUpdates = false
  
  for (const order of orders.value) {
    // 如果订单状态为confirmed且已到开始时间，自动开始租用
    if (order.status === 'confirmed') {
      const startTime = new Date(order.start_time)
      if (now >= startTime) {
        try {
          await orderApi.startRental(order.oid)
          updateOrderStatusLocally(order.oid, 'in_progress')
          hasUpdates = true
          console.log(`订单 ${order.oid} 已自动开始租用`)
        } catch (error) {
          console.error(`自动开始订单 ${order.oid} 失败:`, error)
        }
      }
    }
  }
  
  return hasUpdates
}

// 启动定时检查
const startStatusTimer = () => {
  // 每30秒检查一次状态和更新倒计时显示
  statusCheckTimer = setInterval(async () => {
    if (!loading.value && orders.value.length > 0) {
      await checkAndUpdateOrderStatus()
      // 强制更新组件以刷新倒计时显示
      orders.value = [...orders.value]
    }
  }, 30000) // 30秒检查一次，更频繁地更新倒计时
}

// 停止定时检查
const stopStatusTimer = () => {
  if (statusCheckTimer) {
    clearInterval(statusCheckTimer)
    statusCheckTimer = null
  }
}

// 标签页切换
const handleTabChange = (tabName) => {
  console.log('切换到标签页:', tabName)
}

// 取消订单
const handleCancelOrder = async (oid) => {
  try {
    await ElMessageBox.confirm('确定要取消这个订单吗？', '取消订单', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    // 标记为处理中
    processingOrders.value.add(oid)
    
    // 调用后端API - 使用专门的取消订单方法
    await orderApi.cancelOrder(oid)
    ElMessage.success('订单已取消')
    
    // 本地更新状态，避免重新加载
    updateOrderStatusLocally(oid, 'cancelled')
  } catch (error) {
    if (error !== 'cancel') {
      console.error('取消订单失败:', error)
      ElMessage.error(error?.response?.data?.message || error?.message || '取消订单失败')
    }
  } finally {
    // 移除处理状态
    processingOrders.value.delete(oid)
  }
}

// 确认订单
const handleConfirmOrder = async (oid) => {
  try {
    // 标记为处理中
    processingOrders.value.add(oid)
    
    // 调用后端API - 使用专门的确认订单方法
    await orderApi.confirmOrder(oid)
    ElMessage.success('订单已确认')
    
    // 本地更新状态，避免重新加载
    updateOrderStatusLocally(oid, 'confirmed')
  } catch (error) {
    console.error('确认订单失败:', error)
    ElMessage.error(error?.response?.data?.message || error?.message || '确认订单失败')
  } finally {
    // 移除处理状态
    processingOrders.value.delete(oid)
  }
}

// 开始租用
const handleStartRental = async (oid) => {
  try {
    // 标记为处理中
    processingOrders.value.add(oid)
    
    // 调用后端API - 使用专门的开始租用方法
    await orderApi.startRental(oid)
    ElMessage.success('租用已开始')
    
    // 本地更新状态，避免重新加载
    updateOrderStatusLocally(oid, 'in_progress')
  } catch (error) {
    console.error('开始租用失败:', error)
    ElMessage.error(error?.response?.data?.message || error?.message || '开始租用失败')
  } finally {
    // 移除处理状态
    processingOrders.value.delete(oid)
  }
}

// 完成归还
const handleCompleteReturn = async (oid) => {
  try {
    await ElMessageBox.confirm('确认物品已归还完成？', '完成归还', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'success'
    })
    
    // 标记为处理中
    processingOrders.value.add(oid)
    
    // 调用后端API - 使用专门的完成归还方法
    await orderApi.completeReturn(oid)
    ElMessage.success('归还已完成')
    
    // 本地更新状态，避免重新加载
    updateOrderStatusLocally(oid, 'completed')
  } catch (error) {
    if (error !== 'cancel') {
      console.error('完成归还失败:', error)
      ElMessage.error(error?.response?.data?.message || error?.message || '完成归还失败')
    }
  } finally {
    // 移除处理状态
    processingOrders.value.delete(oid)
  }
}

// 查看订单详情
const viewOrderDetail = (oid) => {
  router.push(`/orders/${oid}`)
}

// 页面加载时获取数据
onMounted(async () => {
  await loadOrders()
  startStatusTimer() // 启动定时检查
})

// 页面卸载时清理定时器
onUnmounted(() => {
  stopStatusTimer()
})
</script>

<style scoped>
.orders-page {
  padding: 20px;
  max-width: 1000px;
  margin: 0 auto;
}

.page-header {
  margin-bottom: 30px;
  text-align: center;
}

.page-header h1 {
  color: #303133;
  margin-bottom: 8px;
}

.page-header p {
  color: #909399;
  margin: 0;
}

.orders-tabs {
  margin-bottom: 30px;
}

.order-card {
  background: white;
  border-radius: 8px;
  padding: 20px;
  margin-bottom: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  border: 1px solid #ebeef5;
}

.order-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  padding-bottom: 12px;
  border-bottom: 1px solid #f5f7fa;
}

.order-no {
  font-weight: 600;
  color: #606266;
  flex: 1;
  min-width: 0;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-shrink: 0;
}

.order-date {
  color: #909399;
  font-size: 14px;
}

.order-content {
  display: flex;
  gap: 16px;
  align-items: flex-start;
}

.item-image {
  width: 80px;
  height: 80px;
  border-radius: 8px;
  object-fit: cover;
  flex-shrink: 0;
}

.order-info {
  flex: 1;
}

.item-title {
  margin: 0 0 12px 0;
  color: #303133;
  font-size: 16px;
  font-weight: 600;
}

.rental-period {
  display: flex;
  align-items: center;
  gap: 6px;
  color: #606266;
  margin: 8px 0;
}

.rental-details {
  display: flex;
  gap: 16px;
  margin: 8px 0;
  color: #909399;
  font-size: 14px;
}

.rental-details span:last-child {
  color: #f56c6c;
  font-weight: 600;
}

.owner-info,
.remark {
  color: #909399;
  font-size: 14px;
  margin: 6px 0;
}

.order-actions {
  display: flex;
  flex-direction: column;
  gap: 8px;
  min-width: 120px;
}

.auto-start-tip {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  color: #67c23a;
  padding: 4px 8px;
  background: #f0f9ff;
  border-radius: 4px;
  border: 1px solid #e1f5fe;
}

@media (max-width: 768px) {
  .orders-page {
    padding: 16px;
  }
  
  .order-content {
    flex-direction: column;
  }
  
  .order-actions {
    flex-direction: row;
    flex-wrap: wrap;
  }
}
</style>