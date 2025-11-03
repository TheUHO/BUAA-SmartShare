<template>
  <div class="orders-page">
    <div class="page-header">
      <h1>我的订单</h1>
      <p>管理您的租赁订单</p>
    </div>

    <el-tabs v-model="activeTab" class="orders-tabs">
      <el-tab-pane label="全部订单" name="all" />
      <el-tab-pane label="待支付" name="pending" />
      <el-tab-pane label="进行中" name="active" />
      <el-tab-pane label="已完成" name="completed" />
      <el-tab-pane label="已取消" name="cancelled" />
    </el-tabs>

    <div class="orders-list">
      <div v-for="order in filteredOrders" :key="order.id" class="order-card">
        <div class="order-header">
          <span class="order-no">订单号: {{ order.id }}</span>
          <el-tag :type="getStatusType(order.status)">{{ getStatusText(order.status) }}</el-tag>
        </div>
        <div class="order-content">
          <img :src="order.image" :alt="order.name" />
          <div class="order-info">
            <h3>{{ order.name }}</h3>
            <p>租期: {{ order.period }}</p>
            <p class="price">总计: ¥{{ order.total }}</p>
          </div>
        </div>
      </div>

      <el-empty v-if="filteredOrders.length === 0" description="暂无订单" />
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

const activeTab = ref('all')

const orders = ref([
  {
    id: 'ORD001',
    name: 'MacBook Pro 16寸',
    image: '/placeholder.jpg',
    period: '2024-03-15 到 2024-03-22',
    total: 1400,
    status: 'active'
  },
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
  margin-bottom: 12px;
}

.order-no {
  font-weight: 600;
  color: #606266;
}

.order-content {
  display: flex;
  gap: 16px;
}

.order-content img {
  width: 80px;
  height: 80px;
  border-radius: 4px;
  object-fit: cover;
}

.order-info h3 {
  margin: 0 0 8px 0;
  color: #303133;
}

.order-info p {
  margin: 4px 0;
  color: #909399;
}

.price {
  font-weight: 600;
  color: #f56c6c;
  font-size: 16px;
}
</style>