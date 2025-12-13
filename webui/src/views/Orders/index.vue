<template>
  <div class="orders-management-page">
    <!-- 页面标题 -->
    <div class="page-header">
      <h1>{{ pageTitle }}</h1>
      <p>{{ pageDescription }}</p>
    </div>

    <!-- 根据路由显示不同内容 -->
    <div class="orders-content">
      <!-- 收到的租赁申请（作为物主） -->
      <div v-if="currentTab === 'rental-requests'">
        <el-card shadow="hover">
          <template #header>
            <div style="display:flex; justify-content:space-between; align-items:center;">
              <div>
                <strong>待处理的租赁申请</strong>
                <span style="color:#909399; margin-left:8px;">(可批量处理)</span>
              </div>
              <div>
                <el-button size="small" type="primary" @click="bulkConfirmSelected" :disabled="selectedPendingIds.length===0">批量确认</el-button>
                <el-button size="small" type="danger" @click="bulkRejectSelected" :disabled="selectedPendingIds.length===0" style="margin-left:8px;">批量拒绝</el-button>
              </div>
            </div>
          </template>

          <div v-if="ownerPendingRequests.length===0" style="padding:20px; text-align:center; color:#909399; font-size:14px;">暂无租赁申请</div>
          <div v-else>
            <el-checkbox-group v-model="selectedPendingIds" style="display:block; padding:12px 0;">
              <div v-for="order in ownerPendingRequests" :key="order.oid" style="display:flex; align-items:flex-start; gap:16px; padding:16px; border:1px solid #ebeef5; background:#fafafa; margin-bottom:16px; border-radius:8px;">
                <el-checkbox :label="order.oid" style="margin-top:6px;"></el-checkbox>
                <img :src="getOrderItemImage(order)" :alt="order.item_title" style="width:90px; height:90px; object-fit:cover; border-radius:6px; flex-shrink:0;" />
                <div style="flex:1; min-width:0; display:flex; flex-direction:column; gap:15px;">
                  <div style="font-weight:600; color:#303133; font-size:16px; line-height:1.0;">{{ order.item_title || order.item_name || '物品' }}</div>
                  <div style="color:#909399; font-size:14px; line-height:0.5;">订单号: #{{ order.oid }}</div>
                  <div style="color:#606266; font-size:14px; line-height:0.5;">申请人: {{ order.renter_name || order.renter_uid }}</div>
                  <div style="color:#909399; font-size:14px; line-height:0.5;">租赁时间: {{ formatDate(order.start_time) }} 至 {{ formatDate(order.end_time) }} ({{ calculateRentalDays(order.start_time, order.end_time) }}天)</div>
                  <div style="color:#E6A23C; font-size:14px; font-weight:600; padding-top:8px; margin-top:4px; border-top:1px dashed #e4e7ed; line-height:0.6;">
                    租金: ¥{{ order.total_rent }} · 押金: ¥{{ order.deposit }} · 总计: ¥{{ parseFloat(order.total_rent || 0) + parseFloat(order.deposit || 0) }}
                  </div>
                </div>
                <div style="display:flex; flex-direction:column; gap:10px; flex-shrink:0;">
                  <el-button size="small" type="primary" @click="confirmOrder(order)">确认</el-button>
                  <el-button size="small" type="danger" @click="cancelOrder(order)">拒绝</el-button>
                </div>
              </div>
            </el-checkbox-group>
          </div>
        </el-card>
      </div>

      <!-- 我的出租（作为物主的已确认订单） -->
      <div v-else-if="currentTab === 'my-leases'">
        <!-- 订单状态标签 -->
        <el-tabs v-model="leasesTab" class="orders-tabs">
          <el-tab-pane label="全部订单" name="all">
            <span slot="label">
              全部 <el-badge :value="myLeaseOrders.length" class="tab-badge" />
            </span>
          </el-tab-pane>
          <el-tab-pane label="已确认" name="confirmed">
            <span slot="label">
              已确认 <el-badge :value="confirmedLeases.length" type="primary" class="tab-badge" />
            </span>
          </el-tab-pane>
          <el-tab-pane label="进行中" name="active">
            <span slot="label">
              进行中 <el-badge :value="activeLeases.length" type="warning" class="tab-badge" />
            </span>
          </el-tab-pane>
          <el-tab-pane label="已完成" name="completed">
            <span slot="label">
              已完成 <el-badge :value="completedLeases.length" type="success" class="tab-badge" />
            </span>
          </el-tab-pane>
          <el-tab-pane label="已取消" name="cancelled">
            <span slot="label">
              已取消 <el-badge :value="cancelledLeases.length" type="info" class="tab-badge" />
            </span>
          </el-tab-pane>
        </el-tabs>

        <!-- 订单列表 -->
        <div v-loading="loadingOrders" class="orders-list">
          <div v-for="order in filteredLeases" :key="order.oid" class="order-card">
            <div class="order-header">
              <span class="order-no">订单号: {{ order.oid }}</span>
              <el-tag :type="getOrderStatusType(order.status)">
                {{ getOrderStatusText(order.status) }}
              </el-tag>
            </div>

            <div class="order-content">
              <div class="order-item-info">
                <img :src="getOrderItemImage(order)" :alt="order.item_title || order.item_name" />
                <div class="item-info">
                  <h4>{{ order.item_title || order.item_name }}</h4>
                  <p class="owner">租赁方: {{ order.renter_name || order.renter_uid }}</p>
                  <p class="rental-period">
                    租赁期限: {{ formatDate(order.start_time) }} 至 {{ formatDate(order.end_time) }}
                    <span class="days">({{ calculateRentalDays(order.start_time, order.end_time) }}天)</span>
                  </p>
                </div>
              </div>

              <div class="order-pricing">
                <div class="price-item">
                  <span>租金</span>
                  <span class="amount">¥{{ order.total_rent }}</span>
                </div>
                <div class="price-item">
                  <span>押金</span>
                  <span class="amount">¥{{ order.deposit }}</span>
                </div>
                <div class="price-item total">
                  <span>总计</span>
                  <span class="amount">¥{{ parseFloat(order.total_rent || 0) + parseFloat(order.deposit || 0) }}</span>
                </div>
              </div>

              <div class="order-actions">
                <el-button size="small" @click="viewOrderDetail(order)">查看详情</el-button>
                <!-- 作为物主的操作 -->
                <el-button
                  v-if="order.status === 'active'"
                  size="small"
                  type="success"
                  @click="completeOrder(order)"
                >
                  确认归还
                </el-button>
                <el-button
                  v-if="order.status === 'active'"
                  size="small"
                  @click="contactRenter(order)"
                >
                  联系租客
                </el-button>
              </div>
            </div>

            <div class="order-footer">
              <span class="create-time">创建时间: {{ formatDateTime(order.created_at) }}</span>
            </div>
          </div>

          <el-empty
            v-if="filteredLeases.length === 0"
            description="暂无订单"
            :image-size="120"
          />
        </div>
      </div>

      <!-- 我的租赁（作为租客的订单） -->
      <div v-else-if="currentTab === 'my-rentals'">
        <!-- 订单状态标签 -->
        <el-tabs v-model="ordersTab" class="orders-tabs">
          <el-tab-pane label="全部订单" name="all">
            <span slot="label">
              全部 <el-badge :value="myRentalOrders.length" class="tab-badge" />
            </span>
          </el-tab-pane>
          <el-tab-pane label="待确认" name="pending">
            <span slot="label">
              待确认 <el-badge :value="pendingOrders.length" type="warning" class="tab-badge" />
            </span>
          </el-tab-pane>
          <el-tab-pane label="已确认" name="confirmed">
            <span slot="label">
              已确认 <el-badge :value="confirmedOrders.length" type="primary" class="tab-badge" />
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
                <img :src="getOrderItemImage(order)" :alt="order.item_title || order.item_name" />
                <div class="item-info">
                  <h4>{{ order.item_title || order.item_name }}</h4>
                  <p class="owner">出租方: {{ order.owner_name }}</p>
                  <p class="rental-period">
                    租赁期限: {{ formatDate(order.start_time) }} 至 {{ formatDate(order.end_time) }}
                    <span class="days">({{ calculateRentalDays(order.start_time, order.end_time) }}天)</span>
                  </p>
                </div>
              </div>

              <div class="order-pricing">
                <div class="price-item">
                  <span>租金</span>
                  <span class="amount">¥{{ order.total_rent }}</span>
                </div>
                <div class="price-item">
                  <span>押金</span>
                  <span class="amount">¥{{ order.deposit }}</span>
                </div>
                <div class="price-item total">
                  <span>总计</span>
                  <span class="amount">¥{{ parseFloat(order.total_rent || 0) + parseFloat(order.deposit || 0) }}</span>
                </div>
              </div>

              <div class="order-actions">
                <el-button size="small" @click="viewOrderDetail(order)">查看详情</el-button>
                <!-- 作为租客的操作 -->
                <!-- 注意：现在订单创建时已立即支付，不再需要"立即支付"按钮 -->
                <el-button
                  v-if="order.status === 'pending' && order.renter_uid === userStore.userInfo?.uid"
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
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useUserStore } from '@/store/user'
import { orderApi, reviewApi, messageApi } from '@/api'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

// 响应式数据
const myOrders = ref([])
const selectedPendingIds = ref([])
const loadingOrders = ref(false)
const ordersTab = ref('all')
const leasesTab = ref('all')

// 当前标签页
const currentTab = computed(() => {
  return route.meta.tab || 'my-rentals'
})

// Computed properties for orders
// 我的租赁订单（作为租客的订单）
const myRentalOrders = computed(() => {
  const uid = userStore.userInfo?.uid
  if (!uid) return []
  return myOrders.value.filter(order => order.renter_uid === uid)
})

// 我的出租订单（作为物主的已确认订单，不包括 pending）
const myLeaseOrders = computed(() => {
  const uid = userStore.userInfo?.uid
  if (!uid) return []
  return myOrders.value.filter(order => order.owner_uid === uid && order.status !== 'pending')
})

// 物主的pending请求
const ownerPendingRequests = computed(() => {
  const uid = userStore.userInfo?.uid
  if (!uid) return []
  return myOrders.value.filter(o => o.status === 'pending' && o.owner_uid === uid)
})

// 订单状态分类（我的租赁）
const pendingOrders = computed(() => myRentalOrders.value.filter(order => order.status === 'pending'))
const confirmedOrders = computed(() => myRentalOrders.value.filter(order => order.status === 'confirmed'))
const activeOrders = computed(() => myRentalOrders.value.filter(order => order.status === 'active'))
const completedOrders = computed(() => myRentalOrders.value.filter(order => order.status === 'completed'))
const cancelledOrders = computed(() => myRentalOrders.value.filter(order => order.status === 'cancelled'))

const filteredOrders = computed(() => {
  const orders = myRentalOrders.value
  if (ordersTab.value === 'all') return orders
  return orders.filter(order => order.status === ordersTab.value)
})

// 出租订单状态分类
const confirmedLeases = computed(() => myLeaseOrders.value.filter(order => order.status === 'confirmed'))
const activeLeases = computed(() => myLeaseOrders.value.filter(order => order.status === 'active' || order.status === 'in_progress'))
const completedLeases = computed(() => myLeaseOrders.value.filter(order => order.status === 'completed'))
const cancelledLeases = computed(() => myLeaseOrders.value.filter(order => order.status === 'cancelled'))

const filteredLeases = computed(() => {
  const orders = myLeaseOrders.value
  if (leasesTab.value === 'all') return orders
  if (leasesTab.value === 'active') {
    // 进行中包括 'active' 和 'in_progress' 两种状态
    return orders.filter(order => order.status === 'active' || order.status === 'in_progress')
  }
  return orders.filter(order => order.status === leasesTab.value)
})

// 页面标题和描述
const pageTitle = computed(() => {
  const titles = {
    'my-rentals': '我的租赁',
    'my-leases': '我的出租',
    'rental-requests': '收到的申请'
  }
  return titles[currentTab.value] || '订单管理'
})

const pageDescription = computed(() => {
  const descriptions = {
    'my-rentals': '管理您作为租客的所有订单',
    'my-leases': '管理您作为物主的出租订单',
    'rental-requests': '处理其他用户的租赁申请'
  }
  return descriptions[currentTab.value] || '管理您的订单'
})

// Utility functions
const formatDate = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return `${date.getMonth() + 1}月${date.getDate()}日`
}

const formatDateTime = (dateTimeStr) => {
  if (!dateTimeStr) return ''

  // 创建Date对象，处理UTC时间
  const date = new Date(dateTimeStr)

  // 转换为北京时间 (UTC+8)
  const beijingTime = new Date(date.getTime() + (8 * 60 * 60 * 1000) + (date.getTimezoneOffset() * 60 * 1000))

  // 格式化为 YYYY-MM-DD HH:mm
  const year = beijingTime.getFullYear()
  const month = String(beijingTime.getMonth() + 1).padStart(2, '0')
  const day = String(beijingTime.getDate()).padStart(2, '0')
  const hours = String(beijingTime.getHours()).padStart(2, '0')
  const minutes = String(beijingTime.getMinutes()).padStart(2, '0')

  return `${year}-${month}-${day} ${hours}:${minutes}`
}

const calculateRentalDays = (startTime, endTime) => {
  if (!startTime || !endTime) return 0
  const start = new Date(startTime)
  const end = new Date(endTime)
  start.setHours(0, 0, 0, 0)
  end.setHours(0, 0, 0, 0)
  const diffTime = end - start
  const diffDays = Math.floor(diffTime / (1000 * 60 * 60 * 24))
  return diffDays + 1
}

const getOrderItemImage = (order) => {
  try {
    if (order.item_image_urls) {
      const imageUrls = typeof order.item_image_urls === 'string' 
        ? JSON.parse(order.item_image_urls) 
        : order.item_image_urls
      if (Array.isArray(imageUrls) && imageUrls.length > 0) {
        return imageUrls[0]
      }
    }
    if (order.item_image) return order.item_image
    if (order.image_url) return order.image_url
  } catch (e) {
    console.warn('解析订单图片失败:', e)
  }
  return '/placeholder.jpg'
}

// Business logic functions
const loadMyOrders = async () => {
  try {
    if (!userStore.userInfo?.uid) return

    loadingOrders.value = true
    const renterResp = await orderApi.getUserOrders(userStore.userInfo.uid, { role: 'renter' })
    const renterOrders = (renterResp && renterResp.data) ? renterResp.data : []
    const ownerResp = await orderApi.getUserOrders(userStore.userInfo.uid, { role: 'owner' })
    const ownerOrders = (ownerResp && ownerResp.data) ? ownerResp.data : []

    myOrders.value = ownerOrders.concat(renterOrders)
  } catch (error) {
    console.error('加载我的订单失败:', error)
    ElMessage.error('加载订单数据失败')
    myOrders.value = []
  } finally {
    loadingOrders.value = false
  }
}

const confirmOrder = async (order) => {
  try {
    await ElMessageBox.confirm('确认该租赁申请并生成租赁订单？', '确认订单', {
      confirmButtonText: '确认',
      cancelButtonText: '取消',
      type: 'warning'
    })

    const resp = await orderApi.confirmOrder(order.oid)
    if (resp && resp.status === 'success') {
      order.status = resp.data && resp.data.order ? resp.data.order.status : 'confirmed'
      ElMessage.success('已确认订单')
      // 刷新订单列表
      await loadMyOrders()
    } else {
      ElMessage.error('确认失败')
    }
  } catch (err) {
    if (err !== 'cancel') {
      console.error('确认订单失败:', err)
    }
  }
}

const cancelOrder = async (order) => {
  try {
    await ElMessageBox.confirm('确定要取消该订单吗?', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '再想想',
      type: 'warning'
    })

    await orderApi.cancelOrder(order.oid)
    order.status = 'cancelled'
    ElMessage.success('订单已取消')
    await loadMyOrders()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('取消订单失败:', error)
      ElMessage.error('取消订单失败，请重试')
    }
  }
}

const bulkConfirmSelected = async () => {
  if (selectedPendingIds.value.length === 0) return
  const ids = [...selectedPendingIds.value]
  try {
    await Promise.all(ids.map(async (oid) => {
      await orderApi.confirmOrder(oid)
      const ord = myOrders.value.find(o => o.oid === oid)
      if (ord) ord.status = 'confirmed'
    }))
    ElMessage.success('批量确认完成')
    selectedPendingIds.value = []
    await loadMyOrders()
  } catch (e) {
    console.error('批量确认失败', e)
    ElMessage.error('批量确认失败')
  }
}

const bulkRejectSelected = async () => {
  if (selectedPendingIds.value.length === 0) return
  const ids = [...selectedPendingIds.value]
  try {
    await Promise.all(ids.map(async (oid) => {
      await orderApi.cancelOrder(oid)
      const ord = myOrders.value.find(o => o.oid === oid)
      if (ord) ord.status = 'cancelled'
    }))
    ElMessage.success('批量拒绝完成')
    selectedPendingIds.value = []
    await loadMyOrders()
  } catch (e) {
    console.error('批量拒绝失败', e)
    ElMessage.error('批量拒绝失败')
  }
}

// 订单状态辅助函数
const getOrderStatusType = (status) => {
  const types = {
    'pending': 'warning',
    'confirmed': 'primary',
    'active': 'success',
    'in_progress': 'success',
    'completed': 'info',
    'cancelled': 'danger'
  }
  return types[status] || ''
}

const getOrderStatusText = (status) => {
  const texts = {
    'pending': '待确认',
    'confirmed': '已确认',
    'active': '进行中',
    'in_progress': '进行中',
    'completed': '已完成',
    'cancelled': '已取消',
    'rejected': '已拒绝'
  }
  return texts[status] || status
}

// 其他订单操作函数
const goToItems = () => {
  router.push('/items')
}

const viewOrderDetail = (order) => {
  if (order && order.oid) {
    // 传递当前标签页信息，以便返回时能正确跳转
    const fromTab = currentTab.value === 'my-rentals' ? 'my-rentals' : 'my-leases'
    router.push({
      path: `/orders/${order.oid}`,
      query: { from: fromTab }
    })
  }
}

// 注意：这个函数已不再使用，因为订单创建时已立即支付
const payOrder = async (order) => {
  // 订单创建时已立即支付，不再需要单独的支付功能
  // 保留此函数是为了代码兼容性，但实际上不会被调用
  console.log('⚠️ payOrder函数被调用，但订单在创建时已立即支付')
  ElMessage.info('订单在创建时已立即支付，无需再次支付')
}

const completeOrder = async (order) => {
  try {
    await ElMessageBox.confirm('确认已归还物品并完成订单吗?', '提示', {
      confirmButtonText: '确认完成',
      cancelButtonText: '取消',
      type: 'success'
    })

    await orderApi.completeReturn(order.oid)
    order.status = 'completed'
    ElMessage.success('订单已完成，押金将在3个工作日内退回')
    await loadMyOrders()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('完成订单失败:', error)
      ElMessage.error('完成订单失败，请重试')
    }
  }
}

const reviewOrder = async (order) => {
  try {
    let rating = 5
    const { value: ratingValue } = await ElMessageBox.prompt(
      '请为本次租赁评分 (1-5 星):',
      '物品评分',
      {
        confirmButtonText: '下一步',
        cancelButtonText: '取消',
        inputType: 'text',
        inputValue: '5',
        inputValidator: (value) => {
          const num = parseInt(value)
          if (isNaN(num) || num < 1 || num > 5) {
            return '请输入 1 到 5 之间的数字'
          }
          return true
        }
      }
    )
    rating = parseInt(ratingValue)

    const { value: comment } = await ElMessageBox.prompt(
      '请分享您的租赁体验:',
      '撰写评价',
      {
        confirmButtonText: '提交',
        cancelButtonText: '取消',
        inputType: 'textarea',
        inputPlaceholder: '分享您的体验...',
        inputValidator: (value) => {
          if (!value || value.trim().length === 0) {
            return '请输入评价内容'
          }
          return true
        }
      }
    )

    const reviewData = {
      oid: order.oid,
      reviewer_uid: userStore.userInfo.uid,
      reviewee_uid: order.item_uid || order.owner_uid,
      rating: rating,
      comment: comment,
      is_anonymous: false
    }

    console.log('Review data being sent:', reviewData)
    const response = await reviewApi.createReview(reviewData)
    console.log('Review response:', response)
    if (response && response.status === 'success') {
      ElMessage.success('评价提交成功')
      order.reviewed = true
    } else {
      ElMessage.error('提交评价失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Review submission error:', error)
      if (error.response) {
        console.error('Error response data:', error.response.data)
        console.error('Error response status:', error.response.status)
        const errorMessage = error.response.data?.message || error.response.data?.error || '提交评价失败'
        ElMessage.error(errorMessage)
      } else {
        ElMessage.error('提交评价失败')
      }
    }
  }
}

const contactOwner = async (order) => {
  try {
    const response = await messageApi.sendMessage({
      sender_uid: userStore.userInfo.uid,
      receiver_uid: order.owner_uid,
      content: `Hi, I am interested in your rental regarding order ${order.oid}. Can we discuss further?`
    })

    if (response && response.status === 'success') {
      ElMessage.success('Message sent to owner')
    }

    router.push({
      path: '/messages',
      query: {
        userId: order.owner_uid,
        userName: order.owner_name || 'Owner'
      }
    })
  } catch (error) {
    console.error('Failed to contact owner:', error)
    ElMessage.error('Failed to send message')
  }
}

const contactRenter = async (order) => {
  try {
    const response = await messageApi.sendMessage({
      sender_uid: userStore.userInfo.uid,
      receiver_uid: order.renter_uid,
      content: `Hi, regarding your rental order ${order.oid}, please feel free to contact me if you have any questions.`
    })

    if (response && response.status === 'success') {
      ElMessage.success('已发送消息给租客')
    }

    router.push({
      path: '/messages',
      query: {
        userId: order.renter_uid,
        userName: order.renter_name || 'Renter'
      }
    })
  } catch (error) {
    console.error('Failed to contact renter:', error)
    ElMessage.error('Failed to send message')
  }
}

onMounted(() => {
  console.log('订单管理页面加载，当前标签:', currentTab.value)
  loadMyOrders()
})
</script>

<style scoped>
.orders-management-page {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.page-header {
  margin-bottom: 30px;
}

.page-header h1 {
  font-size: 28px;
  color: #303133;
  margin-bottom: 8px;
}

.page-header p {
  color: #909399;
  font-size: 14px;
}

.section-title {
  font-size: 20px;
  color: #303133;
  margin-bottom: 20px;
  padding-bottom: 10px;
  border-bottom: 2px solid #409eff;
}

.orders-content {
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

/* 订单列表样式 */
.orders-tabs {
  margin-bottom: 20px;
}

.tab-badge {
  margin-left: 5px;
}

.orders-list {
  min-height: 200px;
}

.order-card {
  border: 1px solid #ebeef5;
  border-radius: 8px;
  padding: 20px;
  margin-bottom: 20px;
  background: #fff;
  transition: all 0.3s;
}

.order-card:hover {
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.order-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
  padding-bottom: 15px;
  border-bottom: 1px solid #f0f0f0;
}

.order-no {
  font-size: 14px;
  color: #909399;
}

.order-content {
  display: flex;
  gap: 20px;
  flex-wrap: wrap;
}

.order-item-info {
  display: flex;
  gap: 15px;
  flex: 1;
  min-width: 300px;
}

.order-item-info img {
  width: 100px;
  height: 100px;
  object-fit: cover;
  border-radius: 8px;
  flex-shrink: 0;
}

.item-info {
  flex: 1;
}

.item-info h4 {
  font-size: 16px;
  color: #303133;
  margin: 0 0 10px 0;
}

.item-info p {
  font-size: 14px;
  color: #606266;
  margin: 5px 0;
}

.item-info .owner {
  color: #909399;
}

.item-info .rental-period {
  color: #606266;
}

.item-info .days {
  color: #409eff;
  font-weight: 500;
}

.order-pricing {
  min-width: 200px;
  padding: 15px;
  background: #f5f7fa;
  border-radius: 6px;
}

.price-item {
  display: flex;
  justify-content: space-between;
  margin-bottom: 10px;
  font-size: 14px;
}

.price-item span:first-child {
  color: #909399;
}

.price-item .amount {
  color: #303133;
  font-weight: 500;
}

.price-item.total {
  margin-top: 10px;
  padding-top: 10px;
  border-top: 1px dashed #dcdfe6;
  font-size: 16px;
  font-weight: 600;
}

.price-item.total .amount {
  color: #f56c6c;
}

.order-actions {
  display: flex;
  flex-direction: column;
  gap: 8px;
  align-items: center;
  flex-wrap: wrap;
}

.order-actions .el-button {
  width: 100px !important;
  margin: 0 !important;
  text-align: center;
  display: block;
}

.order-footer {
  margin-top: 15px;
  padding-top: 15px;
  border-top: 1px solid #f0f0f0;
  text-align: right;
}

.create-time {
  font-size: 12px;
  color: #c0c4cc;
}
</style>
