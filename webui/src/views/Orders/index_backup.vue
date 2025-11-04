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
          <el-tag :type="getStatusType(order.status)">{{ getStatusText(order.status) }}</el-tag>
          <span class="order-date">{{ formatDate(order.created_at) }}</span>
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
              <span>日租金: ¥{{ order.daily_rent }}</span>
              <span>押金: ¥{{ order.deposit }}</span>
              <span>总金额: ¥{{ order.total_rent + order.deposit }}</span>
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
              @click="handleCancelOrder(order.oid)"
            >
              取消订单
            </el-button>
            
            <el-button 
              v-if="order.status === 'pending' && order.owner_uid === userStore.userInfo?.uid" 
              type="primary" 
              size="small"
              @click="handleConfirmOrder(order.oid)"
            >
              确认租出
            </el-button>
            
            <el-button 
              v-if="order.status === 'confirmed'" 
              type="success" 
              size="small"
              @click="handleStartRental(order.oid)"
            >
              开始租用
            </el-button>
            
            <el-button 
              v-if="order.status === 'in_progress'" 
              type="warning" 
              size="small"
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
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Calendar } from '@element-plus/icons-vue'
import { orderApi } from '@/api'
import { useUserStore } from '@/store/user'

const userStore = useUserStore()

// 响应式数据
const activeTab = ref('all')
const loading = ref(false)
const orders = ref([])

// 计算属性
const filteredOrders = computed(() => {
  if (activeTab.value === 'all') {
    return orders.value
  }
  return orders.value.filter(order => order.status === activeTab.value)
})

// 方法
const formatDate = (dateString) => {
  if (!dateString) return ''
  return new Date(dateString).toLocaleDateString('zh-CN')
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
const loadOrders = async () => {
  try {
    loading.value = true
    
    // 如果用户未登录，显示提示
    if (!userStore.isLoggedIn) {
      ElMessage.warning('请先登录')
      return
    }

    const response = await orderApi.getUserOrders(userStore.userInfo.uid)
    
    if (response.status === 'success') {
      orders.value = response.data || []
      ElMessage.success(`加载了 ${orders.value.length} 个订单`)
    } else {
      ElMessage.warning('加载订单失败，使用模拟数据')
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
    ElMessage.error('加载订单失败')
  } finally {
    loading.value = false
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
    
    await orderApi.cancelOrder(oid, '用户主动取消')
    ElMessage.success('订单已取消')
    loadOrders() // 重新加载订单
  } catch (error) {
    if (error !== 'cancel') {
      console.error('取消订单失败:', error)
      ElMessage.error('取消订单失败')
    }
  }
}

// 确认订单
const handleConfirmOrder = async (oid) => {
  try {
    await orderApi.confirmOrder(oid)
    ElMessage.success('订单已确认')
    loadOrders()
  } catch (error) {
    console.error('确认订单失败:', error)
    ElMessage.error('确认订单失败')
  }
}

// 开始租用
const handleStartRental = async (oid) => {
  try {
    await orderApi.startRental(oid)
    ElMessage.success('租用已开始')
    loadOrders()
  } catch (error) {
    console.error('开始租用失败:', error)
    ElMessage.error('开始租用失败')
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
    
    await orderApi.completeReturn(oid)
    ElMessage.success('归还已完成')
    loadOrders()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('完成归还失败:', error)
      ElMessage.error('完成归还失败')
    }
  }
}

// 查看订单详情
const viewOrderDetail = (oid) => {
  ElMessage.info('订单详情功能开发中...')
  // TODO: 跳转到订单详情页面
}

// 页面加载时获取数据
onMounted(() => {
  loadOrders()
})
</script>
  {
    id: 'ORD002', 
    name: '索尼相机A7III',
    image: '/placeholder.jpg',
    period: '2024-03-10 到 2024-03-17',
    total: 1050,
    status: 'completed'
  }
])

const filteredOrders = computed(() => {
  if (activeTab.value === 'all') return orders.value
  return orders.value.filter(order => order.status === activeTab.value)
})

const getStatusType = (status) => {
  const types = {
    'pending': 'danger',
    'active': 'warning', 
    'completed': 'success',
    'cancelled': 'info'
  }
  return types[status] || ''
}

const getStatusText = (status) => {
  const texts = {
    'pending': '待支付',
    'active': '进行中',
    'completed': '已完成', 
    'cancelled': '已取消'
  }
  return texts[status] || status
}
</script>

<style scoped>
.orders-page {
  padding: 20px;
  max-width: 1000px;
  margin: 0 auto;
}

.page-header h1 {
  margin: 0 0 8px 0;
  color: #303133;
}

.page-header p {
  margin: 0 0 24px 0;
  color: #909399;
}

.orders-tabs {
  margin-bottom: 20px;
}

.order-card {
  background: white;
  border-radius: 8px;
  padding: 16px;
  margin-bottom: 16px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.order-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
// 页面加载时获取数据
onMounted(() => {
  loadOrders()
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