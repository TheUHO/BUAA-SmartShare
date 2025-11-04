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
            :src="order.item_image || '/src/assets/images/item-placeholder.jpg'" 
            :alt="order.item_title" 
            class="item-image"
          />
          <div class="item-details">
            <h2>{{ order.item_title }}</h2>
            <p class="item-desc">{{ order.item_description }}</p>
          </div>
        </div>

        <!-- 租期信息 -->
        <div class="rental-info">
          <h3>租期信息</h3>
          <div class="info-grid">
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

        <!-- 备注信息 -->
        <div class="remark-info" v-if="order.remark">
          <h3>备注信息</h3>
          <p>{{ order.remark }}</p>
        </div>

        <!-- 操作按钮 -->
        <div class="action-buttons">
          <!-- 这里后续添加订单操作按钮 -->
        </div>
      </el-card>

      <el-empty v-else-if="!loading" description="订单不存在或已被删除" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft } from '@element-plus/icons-vue'
import { orderApi } from '@/api'

const route = useRoute()
const router = useRouter()

// 响应式数据
const loading = ref(true)
const order = ref(null)

// 获取订单ID
const oid = route.params.oid

// 方法
const goBack = () => {
  router.push('/orders')
}

const formatDateTime = (dateString) => {
  if (!dateString) return ''
  return new Date(dateString).toLocaleString('zh-CN')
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

.rental-info, .fee-info, .remark-info {
  margin-bottom: 24px;
}

.rental-info h3, .fee-info h3, .remark-info h3 {
  margin: 0 0 16px 0;
  font-size: 16px;
  color: #606266;
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 12px;
}

.info-item {
  display: flex;
  justify-content: space-between;
  padding: 8px 0;
}

.info-item label {
  color: #909399;
  font-weight: 500;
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
