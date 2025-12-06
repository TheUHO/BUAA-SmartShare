<template>
  <div class="pay-container">
    <div class="page-header">
      <h1>订单支付</h1>
    </div>

    <div class="pay-content">
      <div class="loading-state" v-if="loading">
        <el-skeleton :rows="5" animated />
      </div>

      <div class="pay-form" v-else-if="order">
        <!-- 订单信息 -->
        <el-card class="order-info-card">
          <template #header>
            <div class="card-header">
              <span>订单详情</span>
            </div>
          </template>

          <el-descriptions :column="2" border>
            <el-descriptions-item label="订单号">{{ order.oid }}</el-descriptions-item>
            <el-descriptions-item label="订单状态">
              <el-tag :type="getStatusType(order.status)">{{ order.status }}</el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="物品名称" :span="2">
              {{ order.item_name || '未知物品' }}
            </el-descriptions-item>
            <el-descriptions-item label="租赁周期">
              {{ formatDate(order.start_time) }} 至 {{ formatDate(order.end_time) }}
            </el-descriptions-item>
            <el-descriptions-item label="租赁天数">
              {{ calculateDays(order.start_time, order.end_time) }} 天
            </el-descriptions-item>
          </el-descriptions>
        </el-card>

        <!-- 费用清单 -->
        <el-card class="pricing-card">
          <template #header>
            <div class="card-header">
              <span>费用清单</span>
            </div>
          </template>

          <div class="pricing-items">
            <div class="pricing-item">
              <span>日租金</span>
              <span class="price">¥{{ order.daily_rent.toFixed(2) }}</span>
            </div>
            <div class="pricing-item">
              <span>租赁天数</span>
              <span>{{ calculateDays(order.start_time, order.end_time) }} 天</span>
            </div>
            <div class="pricing-item">
              <span>租赁费用小计</span>
              <span class="price">¥{{
                (order.daily_rent * calculateDays(order.start_time, order.end_time)).toFixed(2)
              }}</span>
            </div>
            <el-divider />
            <div class="pricing-item">
              <span>押金</span>
              <span class="price">¥{{ order.deposit.toFixed(2) }}</span>
            </div>
            <el-divider />
            <div class="pricing-item total">
              <span>支付总额</span>
              <span class="price total">¥{{ order.total_rent.toFixed(2) }}</span>
            </div>
          </div>
        </el-card>

        <!-- 账户信息 -->
        <el-card class="account-card">
          <template #header>
            <div class="card-header">
              <span>账户信息</span>
            </div>
          </template>

          <div class="account-info">
            <div class="info-item">
              <span>当前余额</span>
              <span class="balance" :class="{ insufficient: insufficientBalance }">
                ¥{{ userBalance.toFixed(2) }}
              </span>
            </div>
            <div v-if="insufficientBalance" class="warning">
              <el-alert
                title="余额不足"
                type="error"
                :closable="false"
                description="您的平台货币余额不足，请先充值"
              />
            </div>
          </div>
        </el-card>

        <!-- 支付确认 -->
        <el-card class="confirm-card">
          <template #header>
            <div class="card-header">
              <span>确认支付</span>
            </div>
          </template>

          <div class="confirm-info">
            <el-alert
              title="支付方式：平台货币"
              type="info"
              :closable="false"
              description="此订单使用平台货币(虚拟货币)进行支付，支付成功后不可退款，请确认订单信息无误"
            />
          </div>

          <div class="button-group">
            <el-button @click="backToOrder">返回订单</el-button>
            <el-button
              type="primary"
              @click="handlePay"
              :loading="paying"
              :disabled="insufficientBalance || order.status !== 'pending'"
            >
              确认支付 ¥{{ order.total_rent.toFixed(2) }}
            </el-button>
          </div>
        </el-card>
      </div>

      <div class="empty-state" v-else>
        <el-empty description="订单不存在或已过期" />
        <el-button type="primary" @click="$router.push('/orders')">返回订单列表</el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useUserStore } from '@/store/user'
import { orderApi, userApi } from '@/api/index'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const loading = ref(true)
const paying = ref(false)
const order = ref(null)
const userBalance = ref(0)

const oid = computed(() => route.params.oid)

// 检查是否余额不足
const insufficientBalance = computed(() => {
  return order.value && userBalance.value < order.value.total_rent
})

// 获取支付信息
const loadPaymentInfo = async () => {
  if (!oid.value) {
    ElMessage.error('订单ID不存在')
    return
  }

  try {
    loading.value = true

    // 获取订单信息
    const orderResp = await orderApi.getPaymentInfo(oid.value)
    if (orderResp.status === 'success') {
      order.value = orderResp.data.order
      userBalance.value = orderResp.data.renter_coin || 0
    } else {
      ElMessage.error('获取订单信息失败')
    }
  } catch (error) {
    console.error('加载支付信息失败:', error)
    ElMessage.error('加载支付信息失败，请重试')
  } finally {
    loading.value = false
  }
}

// 计算天数
const calculateDays = (startTime, endTime) => {
  if (!startTime || !endTime) return 1
  const start = new Date(startTime)
  const end = new Date(endTime)
  const diff = end - start
  return Math.max(1, Math.ceil(diff / (1000 * 60 * 60 * 24)))
}

// 格式化日期
const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  return date.toLocaleDateString('zh-CN')
}

// 获取状态类型
const getStatusType = (status) => {
  const statusMap = {
    pending: 'warning',
    payment_required: 'danger',
    confirmed: 'success',
    in_progress: 'info',
    completed: 'success',
    cancelled: 'info',
    dispute: 'danger'
  }
  return statusMap[status] || 'info'
}

// 处理支付
const handlePay = async () => {
  if (!order.value || insufficientBalance.value) {
    ElMessage.error('无法进行支付')
    return
  }

  try {
    await ElMessageBox.confirm(
      `确认支付 ¥${order.value.total_rent.toFixed(2)} 的平台货币完成此订单吗？`,
      '确认支付',
      {
        confirmButtonText: '确认',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    paying.value = true

    const response = await orderApi.payOrder(oid.value, {
      payment_method: 'platform_coin'
    })

    if (response.status === 'success') {
      ElMessage.success('支付成功！订单已确认')

      // 更新用户信息中的货币
      if (response.data?.payment) {
        userStore.updateUserCoin(response.data.payment.renter_coin_after)
      }

      // 延迟跳转
      setTimeout(() => {
        router.push(`/orders/${oid.value}`)
      }, 1500)
    } else {
      ElMessage.error(response.message || '支付失败')
    }
  } catch (error) {
    if (error && error.message !== 'cancel') {
      console.error('支付失败:', error)
      ElMessage.error('支付过程中出错，请重试')
    }
  } finally {
    paying.value = false
  }
}

// 返回订单
const backToOrder = () => {
  if (oid.value) {
    router.push(`/orders/${oid.value}`)
  } else {
    router.push('/orders')
  }
}

onMounted(() => {
  loadPaymentInfo()
})
</script>

<style scoped>
.pay-container {
  min-height: 100vh;
  background: #f5f7fa;
}

.page-header {
  padding: 24px;
  background: white;
  border-bottom: 1px solid #e4e7ed;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.page-header h1 {
  margin: 0;
  color: #303133;
  font-size: 22px;
  font-weight: 600;
}

.pay-content {
  max-width: 800px;
  margin: 24px auto;
  padding: 0 24px;
}

.loading-state {
  background: white;
  padding: 24px;
  border-radius: 4px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.order-info-card,
.pricing-card,
.account-card,
.confirm-card {
  margin-bottom: 16px;
}

.order-info-card :deep(.el-descriptions__cell),
.pricing-card :deep(.el-descriptions__cell) {
  padding: 12px 16px;
}

.card-header {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.pricing-items {
  padding: 0;
}

.pricing-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 0;
  font-size: 14px;
}

.pricing-item.total {
  border-top: 2px solid #f0f0f0;
  padding-top: 16px;
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.price {
  color: #f56c6c;
  font-weight: 600;
}

.price.total {
  font-size: 18px;
}

.account-info {
  padding: 12px 0;
}

.info-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 0;
  font-size: 14px;
}

.balance {
  color: #409eff;
  font-weight: 600;
  font-size: 16px;
}

.balance.insufficient {
  color: #f56c6c;
}

.warning {
  margin-top: 12px;
}

.confirm-info {
  margin-bottom: 20px;
}

.button-group {
  display: flex;
  gap: 12px;
  justify-content: flex-end;
  margin-top: 24px;
}

.button-group .el-button {
  padding: 12px 24px;
}

.empty-state {
  text-align: center;
  padding: 60px 24px;
  background: white;
  border-radius: 4px;
}

.empty-state .el-button {
  margin-top: 16px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .pay-content {
    padding: 0 12px;
  }

  .button-group {
    flex-direction: column;
  }

  .button-group .el-button {
    width: 100%;
  }
}
</style>
