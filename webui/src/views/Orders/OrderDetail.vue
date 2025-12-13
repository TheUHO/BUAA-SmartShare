<template>
  <div class="order-detail-page">
    <div class="page-header">
      <el-button @click="goBack" type="primary" plain>
        <el-icon><ArrowLeft /></el-icon>
        返回订单列表
      </el-button>
      <h1>订单详情</h1>
    </div>

    <div class="order-detail-content" v-loading="loading">
      <el-card v-if="order" class="order-card">
        <!-- 订单基本信息 -->
        <div class="order-header">
          <div class="order-id">订单号：{{ order.oid }}</div>
          <el-tag :type="getStatusType(order.status)" size="large">
            {{ getStatusText(order.status) }}
          </el-tag>
        </div>

        <!-- 物品信息 -->
        <div class="item-info">
          <img
            :src="getItemImage(order)"
            :alt="order.item_title"
            class="item-image"
            @error="handleImageError"
          />
          <div class="item-details">
            <h2>{{ order.item_title || order.item_name }}</h2>
            <p class="item-desc">{{ getItemDescription(order) }}</p>
          </div>
        </div>

        <!-- 租期信息 -->
        <div class="rental-info">
          <h3>租期信息</h3>
          <div class="info-flex">
            <div class="info-item">
              <label>开始时间：</label>
              <span>{{ formatDateTime(order.start_time) }}</span>
            </div>
            <div class="info-item">
              <label>结束时间：</label>
              <span>{{ formatDateTime(order.end_time) }}</span>
            </div>
            <div class="info-item">
              <label>租用天数：</label>
              <span>{{ getRentalDays(order.start_time, order.end_time) }} 天</span>
            </div>
          </div>
        </div>

        <!-- 费用信息 -->
        <div class="fee-info">
          <h3>费用明细</h3>
          <div class="fee-list">
            <div class="fee-item">
              <span>日租金：</span>
              <span>¥{{ parseFloat(order.daily_rent || 0).toFixed(2) }}</span>
            </div>
            <div class="fee-item">
              <span>租金小计：</span>
              <span>¥{{ parseFloat(order.total_rent || 0).toFixed(2) }}</span>
            </div>
            <div class="fee-item">
              <span>押金：</span>
              <span>¥{{ parseFloat(order.deposit || 0).toFixed(2) }}</span>
            </div>
            <div class="fee-item total">
              <span>总金额：</span>
              <span>¥{{ (parseFloat(order.total_rent || 0) + parseFloat(order.deposit || 0)).toFixed(2) }}</span>
            </div>
          </div>
        </div>

        <!-- 订单进度 -->
        <div class="progress-info">
          <h3>订单进度</h3>
          <div class="progress-timeline">
            <div class="timeline-item" :class="{ active: true }">
              <div class="timeline-dot"></div>
              <div class="timeline-content">
                <div class="timeline-title">订单创建</div>
                <div class="timeline-time">{{ formatDateTime(order.created_at) }}</div>
              </div>
            </div>
            
            <div class="timeline-item" :class="{ active: ['confirmed', 'in_progress', 'completed'].includes(order.status) }">
              <div class="timeline-dot"></div>
              <div class="timeline-content">
                <div class="timeline-title">确认租出</div>
                <div class="timeline-time" v-if="['confirmed', 'in_progress', 'completed'].includes(order.status)">
                  {{ order.status === 'pending' ? '待确认' : '已确认' }}
                </div>
              </div>
            </div>
            
            <div class="timeline-item" :class="{ active: ['in_progress', 'completed'].includes(order.status) }">
              <div class="timeline-dot"></div>
              <div class="timeline-content">
                <div class="timeline-title">开始租用</div>
                <div class="timeline-time" v-if="['in_progress', 'completed'].includes(order.status)">
                  {{ formatDateTime(order.start_time) }}
                </div>
              </div>
            </div>
            
            <div class="timeline-item" :class="{ active: order.status === 'completed' }">
              <div class="timeline-dot"></div>
              <div class="timeline-content">
                <div class="timeline-title">完成归还</div>
                <div class="timeline-time" v-if="order.status === 'completed'">
                  {{ formatDateTime(order.actual_return_time || order.end_time) }}
                </div>
              </div>
            </div>
          </div>
        </div>
        <div class="contact-info">
          <h3>联系信息</h3>
          <div class="contact-grid">
            <div class="contact-item" v-if="order.owner_username">
              <label>出租方：</label>
              <span>{{ order.owner_username }}</span>
            </div>
            <div class="contact-item" v-if="order.renter_username">
              <label>租用方：</label>
              <span>{{ order.renter_username }}</span>
            </div>
            <div class="contact-item">
              <label>订单创建：</label>
              <span>{{ formatDateTime(order.created_at) }}</span>
            </div>
            <div class="contact-item" v-if="order.updated_at">
              <label>最后更新：</label>
              <span>{{ formatDateTime(order.updated_at) }}</span>
            </div>
          </div>
        </div>

        <!-- 备注信息 -->
        <div class="remark-info" v-if="order.remark">
          <h3>备注信息</h3>
          <p>{{ order.remark }}</p>
        </div>

        <!-- 操作按钮 -->
        <div class="action-buttons">
          <!-- 待确认状态的操作 -->
          <template v-if="order.status === 'pending'">
            <!-- 租客可以取消订单 -->
            <el-button 
              v-if="order.renter_uid === userStore.userInfo?.uid"
              type="danger" 
              :loading="processing"
              @click="handleCancelOrder"
            >
              取消订单
            </el-button>
            
            <!-- 出租方可以确认订单 -->
            <el-button 
              v-if="order.owner_uid === userStore.userInfo?.uid"
              type="primary" 
              :loading="processing"
              @click="handleConfirmOrder"
            >
              确认租出
            </el-button>
          </template>

          <!-- 已确认状态的操作 -->
          <el-button 
            v-if="order.status === 'confirmed'" 
            type="success" 
            :loading="processing"
            @click="handleStartRental"
          >
            开始租用
          </el-button>

          <!-- 进行中状态的操作 -->
          <el-button 
            v-if="order.status === 'in_progress'" 
            type="warning" 
            :loading="processing"
            @click="handleCompleteReturn"
          >
            完成归还
          </el-button>

          <!-- 通用操作 -->
          <el-button @click="goBack">返回列表</el-button>
        </div>
      </el-card>

      <el-empty v-else-if="!loading" description="订单不存在或已被删除" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ArrowLeft } from '@element-plus/icons-vue'
import { orderApi } from '@/api'
import { useUserStore } from '@/store/user'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

// 响应式数据
const loading = ref(true)
const processing = ref(false)
const order = ref(null)

// 获取订单ID
const oid = route.params.oid

// 方法
const goBack = () => {
  const from = route.query.from
  if (from === 'my-rentals' || from === 'my-leases') {
    router.push(`/orders/${from}`)
  } else {
    // 默认返回我的租赁
    router.push('/orders/my-rentals')
  }
}

const formatDateTime = (dateString) => {
  if (!dateString) return ''
  const date = new Date(dateString)
  // 确保转换为北京时间
  const beijingTime = new Date(date.getTime() + (8 * 60 * 60 * 1000) + (date.getTimezoneOffset() * 60 * 1000))
  return beijingTime.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    hour12: false
  }).replace(/\//g, '-')
}

const getRentalDays = (startTime, endTime) => {
  if (!startTime || !endTime) return 0
  const start = new Date(startTime)
  const end = new Date(endTime)
  const diffTime = Math.abs(end - start)
  return Math.ceil(diffTime / (1000 * 60 * 60 * 24))
}

const getStatusType = (status) => {
  const statusMap = {
    pending: 'warning',
    confirmed: 'primary',
    in_progress: 'success',
    completed: 'info',
    cancelled: 'danger'
  }
  return statusMap[status] || 'info'
}

const getStatusText = (status) => {
  const statusMap = {
    pending: '待确认',
    confirmed: '已确认',
    in_progress: '进行中',
    completed: '已完成',
    cancelled: '已取消'
  }
  return statusMap[status] || status
}

// 获取物品图片
const getItemImage = (order) => {
  // 先使用数据库中存在的图片URL作为默认图
  const defaultImage = 'https://api.dicebear.com/7.x/shapes/svg?seed=item'

  // 尝试多种可能的字段名
  if (order.image_urls && Array.isArray(order.image_urls) && order.image_urls.length > 0) {
    return order.image_urls[0]
  }
  if (order.item_image) {
    return order.item_image
  }
  if (order.image_url) {
    return order.image_url
  }

  // 如果没有图片，使用一个默认的占位图
  return defaultImage
}

// 获取物品描述
const getItemDescription = (order) => {
  // 尝试多种可能的字段名
  if (order.item_description) {
    return order.item_description
  }
  if (order.description) {
    return order.description
  }
  if (order.item_desc) {
    return order.item_desc
  }
  // 如果没有物品描述，使用订单备注
  if (order.remark) {
    return `订单备注：${order.remark}`
  }
  // 显示更友好的默认信息
  return '无备注'
}

// 处理图片加载错误
const handleImageError = (event) => {
  console.log('图片加载失败，使用备用占位图')
  event.target.src = 'https://api.dicebear.com/7.x/shapes/svg?seed=error'
}

// 加载订单详情
const loadOrderDetail = async () => {
  try {
    loading.value = true
    const response = await orderApi.getOrderById(oid)
    
    if (response.status === 'success') {
      order.value = response.data
    } else {
      ElMessage.error('获取订单详情失败')
    }
  } catch (error) {
    console.error('获取订单详情失败:', error)
    ElMessage.error('获取订单详情失败')
  } finally {
    loading.value = false
  }
}

// 订单操作方法
const handleCancelOrder = async () => {
  try {
    await ElMessageBox.confirm('确定要取消这个订单吗？', '取消订单', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    processing.value = true
    await orderApi.cancelOrder(oid)
    ElMessage.success('订单已取消')
    
    // 刷新订单数据
    await loadOrderDetail()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('取消订单失败:', error)
      ElMessage.error(error?.response?.data?.message || error?.message || '取消订单失败')
    }
  } finally {
    processing.value = false
  }
}

const handleConfirmOrder = async () => {
  try {
    processing.value = true
    await orderApi.confirmOrder(oid)
    ElMessage.success('订单已确认')
    
    // 刷新订单数据
    await loadOrderDetail()
  } catch (error) {
    console.error('确认订单失败:', error)
    ElMessage.error(error?.response?.data?.message || error?.message || '确认订单失败')
  } finally {
    processing.value = false
  }
}

const handleStartRental = async () => {
  try {
    processing.value = true
    await orderApi.startRental(oid)
    ElMessage.success('租用已开始')
    
    // 刷新订单数据
    await loadOrderDetail()
  } catch (error) {
    console.error('开始租用失败:', error)
    ElMessage.error(error?.response?.data?.message || error?.message || '开始租用失败')
  } finally {
    processing.value = false
  }
}

const handleCompleteReturn = async () => {
  try {
    await ElMessageBox.confirm('确认物品已归还完成？', '完成归还', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'success'
    })
    
    processing.value = true
    await orderApi.completeReturn(oid)
    ElMessage.success('归还已完成')
    
    // 刷新订单数据
    await loadOrderDetail()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('完成归还失败:', error)
      ElMessage.error(error?.response?.data?.message || error?.message || '完成归还失败')
    }
  } finally {
    processing.value = false
  }
}

// 页面加载时获取数据
onMounted(() => {
  loadOrderDetail()
})
</script>

<style scoped>
.order-detail-page {
  padding: 24px;
  max-width: 800px;
  margin: 0 auto;
}

.page-header {
  margin-bottom: 24px;
  display: flex;
  align-items: center;
  gap: 16px;
}

.page-header h1 {
  margin: 0;
  font-size: 24px;
  color: #303133;
}

.order-detail-content {
  min-height: 400px;
}

.order-card {
  border-radius: 12px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.1);
}

.order-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-bottom: 16px;
  border-bottom: 1px solid #ebeef5;
  margin-bottom: 24px;
}

.order-id {
  font-size: 18px;
  font-weight: 600;
  color: #606266;
}

.item-info {
  display: flex;
  gap: 16px;
  margin-bottom: 24px;
  padding-bottom: 16px;
  border-bottom: 1px solid #f5f7fa;
}

.item-image {
  width: 120px;
  height: 120px;
  border-radius: 8px;
  object-fit: cover;
  flex-shrink: 0;
}

.item-details h2 {
  margin: 0 0 8px 0;
  font-size: 20px;
  color: #303133;
}

.item-desc {
  color: #909399;
  line-height: 1.5;
}

.rental-info, .fee-info, .progress-info, .contact-info, .remark-info {
  margin-bottom: 24px;
}

.rental-info h3, .fee-info h3, .progress-info h3, .contact-info h3, .remark-info h3 {
  margin: 0 0 16px 0;
  font-size: 16px;
  color: #606266;
}

.info-flex {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 12px;
}

.info-item {
  display: flex;
  align-items: center;
  padding: 6px 0;
  min-height: 26px;
  flex: 1;
  min-width: 180px;
}

.info-item label {
  color: #909399;
  font-weight: 500;
  flex-shrink: 0;
  margin-right: 2px;
}

.info-item span {
  color: #303133;
  text-align: right;
  word-break: break-all;
  flex: 1;
  min-width: 0; /* 确保span可以正确收缩 */
}

.contact-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 12px;
}

.contact-item {
  display: flex;
  align-items: center;
  padding: 8px 0;
  min-height: 28px;
}

.contact-item label {
  color: #909399;
  font-weight: 500;
  flex-shrink: 0;
  margin-right: 8px;
}

.contact-item span {
  color: #303133;
  text-align: right;
  word-break: break-all;
  flex: 1;
}

.fee-list {
  background: #f8f9fa;
  border-radius: 8px;
  padding: 16px;
}

.fee-item {
  display: flex;
  justify-content: space-between;
  padding: 8px 0;
}

.fee-item.total {
  border-top: 1px solid #ddd;
  margin-top: 8px;
  padding-top: 12px;
  font-weight: 600;
  font-size: 16px;
  color: #f56c6c;
}

.remark-info p {
  background: #f0f9ff;
  padding: 12px;
  border-radius: 6px;
  border-left: 4px solid #409eff;
  margin: 0;
}

.action-buttons {
  display: flex;
  gap: 12px;
  justify-content: center;
  padding-top: 16px;
  border-top: 1px solid #ebeef5;
}

.progress-timeline {
  position: relative;
  padding-left: 20px;
}

.timeline-item {
  position: relative;
  padding-bottom: 20px;
}

.timeline-item:not(:last-child)::before {
  content: '';
  position: absolute;
  left: -12px;
  top: 12px;
  width: 2px;
  height: calc(100% - 8px);
  background: #dcdfe6;
}

.timeline-item.active:not(:last-child)::before {
  background: #409eff;
}

.timeline-dot {
  position: absolute;
  left: -16px;
  top: 4px;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #dcdfe6;
  border: 2px solid #fff;
  box-shadow: 0 0 0 2px #dcdfe6;
}

.timeline-item.active .timeline-dot {
  background: #409eff;
  box-shadow: 0 0 0 2px #409eff;
}

.timeline-content {
  padding-left: 16px;
}

.timeline-title {
  font-weight: 600;
  color: #606266;
  margin-bottom: 4px;
}

.timeline-time {
  font-size: 12px;
  color: #909399;
}

@media (max-width: 768px) {
  .order-detail-page {
    padding: 16px;
  }
  
  .item-info {
    flex-direction: column;
  }
  
  .item-image {
    width: 100%;
    height: 200px;
  }
  
  .info-grid {
    grid-template-columns: 1fr;
  }
}
</style>
