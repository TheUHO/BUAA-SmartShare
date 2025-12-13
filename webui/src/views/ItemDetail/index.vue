<template>
  <div class="item-detail-page">
    <!-- 面包屑导航 -->
    <div class="breadcrumb-section">
      <el-breadcrumb separator="/">
        <el-breadcrumb-item :to="{ path: '/' }">首页</el-breadcrumb-item>
        <el-breadcrumb-item>{{ categoryName }}</el-breadcrumb-item>
        <el-breadcrumb-item>{{ itemTitle }}</el-breadcrumb-item>
      </el-breadcrumb>
    </div>

    <!-- 物品详情主体 -->
    <div class="detail-content" v-loading="loading">
      <el-row :gutter="24">
        <!-- 左侧：物品图片 -->
        <el-col :span="12">
          <div class="image-section">
            <div class="main-image">
              <el-image
                :src="currentImage"
                fit="cover"
                class="item-main-image"
                :preview-src-list="imageList"
                alt="物品图片"
              />
            </div>
            <div class="image-thumbnails" v-if="imageList.length > 1">
              <div
                v-for="(image, index) in imageList"
                :key="index"
                class="thumbnail"
                :class="{ active: currentImage === image }"
                @click="currentImage = image"
              >
                <el-image :src="image" fit="cover" />
              </div>
            </div>
          </div>
        </el-col>

        <!-- 右侧：物品信息 -->
        <el-col :span="12">
          <div class="info-section">
            <!-- 物品标题和价格 -->
            <div class="title-price">
              <h1 class="item-title">{{ itemInfo.title }}</h1>
              <div class="price-info">
                <span class="price">¥{{ itemInfo.price }}/天</span>
                <span class="deposit">押金: ¥{{ itemInfo.deposit }}</span>
              </div>
            </div>

            <!-- 物品状态 -->
            <div class="status-section">
              <el-tag
                :type="itemInfo.status === 'available' ? 'success' : 'danger'"
                size="large"
              >
                {{ itemInfo.status === 'available' ? '可租用' : '已租出' }}
              </el-tag>
              <span class="view-count">浏览量: {{ itemInfo.view_count }}</span>
            </div>

            <!-- 物品描述 -->
            <div class="description-section">
              <h3>物品描述</h3>
                <div class="description" v-html="renderMarkdown(itemInfo.description)"></div>
            </div>

            <!-- 物品详细信息 -->
            <div class="details-section">
              <h3>详细信息</h3>
              <el-descriptions :column="2" border>
                <el-descriptions-item label="分类">{{ categoryName }}</el-descriptions-item>
                <el-descriptions-item label="新旧程度">{{ itemInfo.condition }}</el-descriptions-item>
                <el-descriptions-item label="发布时间">{{ formatDate(itemInfo.created_at) }}</el-descriptions-item>
                <el-descriptions-item label="所在位置">{{ itemInfo.location }}</el-descriptions-item>
              </el-descriptions>
            </div>

            <!-- 租用操作 -->
            <div class="action-section" v-if="itemInfo.status === 'available'">
              <div class="rental-options">
                <el-form :model="rentalForm" label-position="left" label-width="80px">
                  <el-form-item label="开始时间">
                    <el-date-picker
                      v-model="rentalForm.startDate"
                      type="date"
                      placeholder="选择开始日期"
                      :disabledDate="disabledDate"
                      style="width: 100%"
                    />
                  </el-form-item>
                  <el-form-item label="租用天数">
                    <el-input-number
                      v-model="rentalForm.days"
                      :min="1"
                      :max="30"
                      controls-position="right"
                    />
                  </el-form-item>
                  <el-form-item label="结束时间">
                    <el-date-picker
                      v-model="endDate"
                      type="date"
                      placeholder="结束日期"
                      disabled
                      style="width: 100%"
                    />
                  </el-form-item>
                  <el-form-item label="日租金">
                    <span class="price-display">¥{{ itemInfo.price }}/天</span>
                  </el-form-item>
                  <el-form-item label="押金">
                    <span class="price-display">¥{{ itemInfo.deposit }}</span>
                  </el-form-item>
                  <el-form-item label="总费用">
                    <span class="total-cost">¥{{ totalCost }}</span>
                  </el-form-item>
                  <el-form-item label="账户余额" v-if="userStore.isLoggedIn">
                    <span :class="userStore.coin >= totalCost ? 'balance-sufficient' : 'balance-insufficient'">
                      ¥{{ userStore.coin || 0 }}
                    </span>
                    <el-tooltip v-if="userStore.coin < totalCost" content="余额不足，无法创建订单" placement="top">
                      <el-icon class="balance-warning"><Warning /></el-icon>
                    </el-tooltip>
                  </el-form-item>
                </el-form>
              </div>
              <div class="action-buttons">
                <el-button
                  type="primary"
                  size="large"
                  @click="handleRent"
                  :disabled="userStore.isLoggedIn && userStore.coin < totalCost"
                >
                  {{ userStore.isLoggedIn && userStore.coin < totalCost ? '余额不足' : '立即租用' }}
                </el-button>
                <el-button size="large" @click="handleContact">
                  联系出租方
                </el-button>
                <el-button
                  :type="isFavorited ? 'danger' : 'default'"
                  size="large"
                  @click="handleFavorite"
                  :icon="Star"
                >
                  {{ isFavorited ? '已收藏' : '收藏' }}
                </el-button>
              </div>
            </div>
          </div>
        </el-col>
      </el-row>

      <!-- 出租方信息 -->
      <div class="owner-section">
        <el-card>
          <template #header>
            <h3>出租方信息</h3>
          </template>
          <div class="owner-info">
            <el-avatar :size="60" :src="ownerInfo.avatar" />
            <div class="owner-details">
              <h4>{{ ownerInfo.username }}</h4>
              <div class="owner-stats">
                <el-rate
                  v-model="ownerInfo.rating"
                  disabled
                  show-score
                  text-color="#ff9900"
                />
                <span class="member-since">注册时间: {{ formatDate(ownerInfo.created_at) }}</span>
              </div>
            </div>
            <el-button type="primary" @click="handleContact">发送消息</el-button>
          </div>
        </el-card>
      </div>

      <!-- 评价区域 -->
      <div class="reviews-section">
        <el-card>
          <template #header>
            <h3>用户评价 ({{ reviews.length }})</h3>
          </template>

          <!-- 创建评论表单 -->
          <div class="create-review-form" v-if="userStore.isLoggedIn && showReviewForm">
            <h4>发表评价</h4>
            <el-form :model="reviewForm" label-position="top">
              <el-form-item label="评分">
                <el-rate v-model="reviewForm.rating" :max="5" allow-half />
              </el-form-item>
              <el-form-item label="评论内容">
                <el-input
                  v-model="reviewForm.comment"
                  type="textarea"
                  :rows="4"
                  placeholder="请分享您的使用体验..."
                />
              </el-form-item>
              <el-form-item>
                <el-button type="primary" @click="submitReview">提交评价</el-button>
                <el-button @click="showReviewForm = false">取消</el-button>
              </el-form-item>
            </el-form>
          </div>

          <!-- 评价列表 -->
          <div class="reviews-list">
            <div v-if="reviews.length === 0" style="text-align: center; padding: 20px;">
              <el-empty description="暂无评价" />
              <el-button
                v-if="userStore.isLoggedIn && !showReviewForm"
                type="primary"
                text
                @click="showReviewForm = true"
                style="margin-top: 10px"
              >
                我来评价
              </el-button>
            </div>
            <template v-else>
              <div
                v-for="review in reviews"
                :key="review.rid"
                class="review-item"
              >
                <div class="review-header">
                  <el-avatar :size="40" />
                  <div class="review-meta">
                    <span class="reviewer-name">{{ review.reviewer_name || '用户' }}</span>
                    <el-rate v-model="review.rating" disabled size="small" />
                    <span class="review-date">{{ formatDate(review.created_at) }}</span>
                  </div>
                </div>
                <p class="review-content" v-html="renderMarkdown(review.comment)"></p>
              </div>
              <el-button
                v-if="userStore.isLoggedIn && !showReviewForm"
                type="primary"
                text
                @click="showReviewForm = true"
                style="margin-top: 20px; width: 100%; text-align: center;"
              >
                我来评价
              </el-button>
            </template>
          </div>
        </el-card>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Star, Warning } from '@element-plus/icons-vue'
import { itemApi, orderApi, reviewApi, messageApi } from '@/api'
import { useAppStore } from '@/store/app'
import { useUserStore } from '@/store/user'
import { renderMarkdown } from '@/utils/markdown'

const route = useRoute()
const router = useRouter()
const appStore = useAppStore()
const userStore = useUserStore()

// 响应式数据
const loading = ref(true)
const itemInfo = ref({})
const ownerInfo = ref({})
const reviews = ref([])
const imageList = ref([])
const currentImage = ref('')
const categoryName = ref('')
const showReviewForm = ref(false)
const isFavorited = ref(false)

// 评论表单
const reviewForm = ref({
  rating: 5,
  comment: ''
})

// 租用表单
const rentalForm = ref({
  days: 1,
  startDate: new Date()
})

// 计算属性
const itemTitle = computed(() => itemInfo.value.title || '物品详情')
const totalCost = computed(() => {
  const dailyPrice = itemInfo.value.price || 0
  const deposit = itemInfo.value.deposit || 0
  return dailyPrice * rentalForm.value.days + deposit
})

const endDate = computed(() => {
  if (!rentalForm.value.startDate || !rentalForm.value.days) return null
  const start = new Date(rentalForm.value.startDate)
  const end = new Date(start.getTime() + (rentalForm.value.days - 1) * 24 * 60 * 60 * 1000)
  return end
})

// 禁用过去的日期
const disabledDate = (time) => {
  return time.getTime() < Date.now() - 24 * 60 * 60 * 1000
}

// 格式化日期
const formatDate = (dateString) => {
  if (!dateString) return ''
  return new Date(dateString).toLocaleDateString('zh-CN')
}

// 加载物品详情数据
const loadItemDetail = async () => {
  try {
    loading.value = true
    const itemId = route.params.id

    console.log('Loading item details, ID:', itemId)

    // Call real API to get item details
    const response = await itemApi.getItemById(itemId)
    console.log('Item details API response:', response)

    if (response && response.data) {
      // Handle backend returned data
      const item = response.data

      itemInfo.value = {
        id: item.iid,
        title: item.title,
        price: parseFloat(item.daily_rent),
        deposit: parseFloat(item.deposit),
        status: item.status,
        condition: item.condition || '未指定',
        description: item.description,
        location: item.location || item.campus,
        view_count: item.view_count || 0,
        created_at: item.created_at,
        category_id: item.cid,
        owner_id: item.owner_uid,
        iid: item.iid,
        owner_uid: item.owner_uid
      }

      // Set category name
      categoryName.value = item.category_name || '未分类'

      // Set images
      if (item.image_urls && item.image_urls.length > 0) {
        imageList.value = item.image_urls
        currentImage.value = item.image_urls[0]
      } else {
        imageList.value = ['https://api.dicebear.com/7.x/shapes/svg?seed=item']
        currentImage.value = imageList.value[0]
      }

      // Set owner information
      ownerInfo.value = {
        id: item.owner_uid,
        username: item.owner_name || '出租方',
        avatar: item.owner_avatar || `https://api.dicebear.com/7.x/avataaars/svg?seed=${item.owner_uid}`,
        rating: item.owner_rating || 4.5,
        created_at: item.owner_created_at || '2023-09-01'
      }

      // Load reviews
      loadReviews(itemId)

      // Check if already favorited
      if (userStore.isLoggedIn) {
        checkFavorteMark(itemId)
      }

      ElMessage.success('物品详情加载成功')

    } else {
      throw new Error('Invalid API response format')
    }

  } catch (error) {
    console.error('Failed to load item details:', error)
    ElMessage.error('无法加载物品详情，请稍后重试。')

  } finally {
    loading.value = false
  }
}

// Check if item is favorited
const checkFavorteMark = async (itemId) => {
  try {
    const uid = userStore.userInfo?.uid
    if (!uid) return

    const response = await itemApi.checkFavorite(itemId, uid)
    if (response && response.data && response.data.is_favorited !== undefined) {
      isFavorited.value = response.data.is_favorited
    }
  } catch (error) {
    console.warn('无法检查收藏状态:', error)
    isFavorited.value = false
  }
}

// Load reviews for the item
const loadReviews = async (itemId) => {
  try {
    const response = await reviewApi.getItemReviews(itemId)
    if (response && response.data) {
      reviews.value = Array.isArray(response.data) ? response.data : (response.data.reviews || [])
    }
  } catch (error) {
    console.warn('Failed to load reviews:', error)
    reviews.value = []
  }
}

// Submit review
const submitReview = async () => {
  if (!reviewForm.value.comment.trim()) {
    ElMessage.warning('请输入评论内容')
    return
  }

  try {
    // Find a completed order for this item by current user
    const ordersResponse = await orderApi.getOrders({
      status: 'completed',
      limit: 1
    })

    let oid = null
    if (ordersResponse && ordersResponse.data) {
      const userOrders = Array.isArray(ordersResponse.data) ? ordersResponse.data : ordersResponse.data.orders || []
      const completedOrder = userOrders.find(o => o.iid === itemInfo.value.iid)
      oid = completedOrder?.oid
    }

    if (!oid) {
      ElMessage.warning('你只能评价你租用过的物品')
      return
    }

    const reviewData = {
      oid: oid,
      reviewer_uid: userStore.userInfo.uid,
      reviewee_uid: itemInfo.value.owner_uid,
      rating: reviewForm.value.rating,
      comment: reviewForm.value.comment,
      is_anonymous: false
    }

    const response = await reviewApi.createReview(reviewData)

    if (response && response.status === 'success') {
      ElMessage.success('提交评价成功！')
      reviewForm.value = { rating: 5, comment: '' }
      showReviewForm.value = false
      // Reload reviews
      loadReviews(itemInfo.value.iid)
    } else {
      ElMessage.error('提交评价失败。')
    }

  } catch (error) {
    console.error('Error submitting review:', error)
    ElMessage.error('提交评价失败，请稍后重试。')
  }
}

// Handle rental
const handleRent = async () => {
  // Check if user is logged in
  if (!userStore.isLoggedIn) {
    ElMessage.warning('在租用物品前请先登录')
    router.push('/login')
    return
  }

  // Check if it's own item
  if (itemInfo.value.owner_uid === userStore.userInfo?.uid) {
    ElMessage.warning('无法租用自己的物品')
    return
  }

  // Check user balance
  const userBalance = userStore.coin || 0
  const totalCostValue = totalCost.value

  if (userBalance < totalCostValue) {
    ElMessage.error(`账户余额不足！当前余额：¥${userBalance}，需要：¥${totalCostValue}`)
    return
  }

  try {
    // 显示租用确认弹窗
    const { value: rentalData } = await ElMessageBox.prompt(
      '',
      '确认租用',
      {
        confirmButtonText: '确认支付',
        cancelButtonText: '取消',
        inputType: 'textarea',
        inputPlaceholder: '请输入备注（可选）',
        inputValidator: () => true,
        dangerouslyUseHTMLString: true,
        message: `
          <div style="line-height: 1.8; padding: 10px 0;">
            <h3 style="margin-bottom: 15px; color: #303133;">请确认租用信息：</h3>
            <p style="margin: 8px 0;"><strong>物品：</strong>${itemInfo.value.title}</p>
            <p style="margin: 8px 0;"><strong>开始时间：</strong>${formatDate(rentalForm.value.startDate)}</p>
            <p style="margin: 8px 0;"><strong>租用天数：</strong>${rentalForm.value.days} 天</p>
            <p style="margin: 8px 0;"><strong>日租金：</strong>¥${itemInfo.value.price}</p>
            <p style="margin: 8px 0;"><strong>押金：</strong>¥${itemInfo.value.deposit}</p>
            <p style="margin: 8px 0; color: #409EFF;"><strong>账户余额：</strong>¥${userBalance}</p>
            <p style="margin: 8px 0; color: #E6A23C; font-size: 16px; font-weight: bold;"><strong>总费用：</strong>¥${totalCostValue}</p>
            <p style="margin: 8px 0; color: #67C23A;"><strong>支付后余额：</strong>¥${userBalance - totalCostValue}</p>
            <p style="margin-top: 15px; color: #909399; font-size: 13px;">确认后将立即从您的账户扣除费用，请在下方填写备注（可选）</p>
          </div>
        `
      }
    )

    // Create order data
    const startDate = new Date(rentalForm.value.startDate)
    const endDate = new Date(startDate.getTime() + rentalForm.value.days * 24 * 60 * 60 * 1000)

    const orderData = {
      iid: itemInfo.value.iid,
      renter_uid: userStore.userInfo.uid,
      owner_uid: itemInfo.value.owner_uid,
      start_time: startDate.toISOString(),
      end_time: endDate.toISOString(),
      daily_rent: itemInfo.value.price,
      deposit: itemInfo.value.deposit,
      total_rent: itemInfo.value.price * rentalForm.value.days,
      total_amount: totalCostValue,  // 总金额（押金 + 总租金）
      remark: rentalData || ''
    }

    // 订单创建时会立即支付
    const orderDataWithPayment = {
      ...orderData,
      require_immediate_payment: true,
      payment_method: 'balance'
    }

    const response = await orderApi.createOrder(orderDataWithPayment)

    console.log('📦 创建订单响应:', response)

    if (response && response.status === 'success') {
      const createdOrder = response.data
      const oid = createdOrder ? createdOrder.oid : null

      console.log('🆔 订单ID:', oid, '订单状态:', createdOrder?.status)

      if (oid) {
        // 立即支付订单（从余额扣除）
        try {
          // 传递正确的支付信息给后端
          const paymentData = {
            payment_method: 'balance',
            amount: totalCostValue,         // 明确传递支付金额（押金 + 总租金）
            deposit_amount: itemInfo.value.deposit,  // 押金金额
            rent_amount: itemInfo.value.price * rentalForm.value.days,  // 租金金额
            keep_pending_status: true       // 要求支付后保持pending状态
          }

          console.log('💳 支付请求数据:', paymentData)
          console.log('💳 详细金额分解:', {
            '总金额': totalCostValue,
            '押金': itemInfo.value.deposit,
            '租金': itemInfo.value.price * rentalForm.value.days,
            '押金+租金': itemInfo.value.deposit + (itemInfo.value.price * rentalForm.value.days)
          })

          const payResp = await orderApi.payOrder(oid, paymentData)

          console.log('💳 支付响应:', payResp)
        console.log('📋 支付后订单状态:', payResp.data?.order?.status)
        console.log('📋 支付详情:', payResp.data?.payment)

          if (payResp && payResp.status === 'success') {
            console.log('✅ 支付成功')

            // 记录支付结果信息用于调试
            const orderStatus = payResp.data?.order?.status
            const paymentDetails = payResp.data?.payment
            const deductedAmount = paymentDetails?.total_amount || 0
            const expectedAmount = totalCostValue
            const newBalance = paymentDetails?.renter_coin_after

            console.log('📋 支付结果:', {
              '订单状态': orderStatus,
              '预期扣款': expectedAmount,
              '实际扣款': deductedAmount,
              '差额': Math.abs(deductedAmount - expectedAmount),
              '新余额': newBalance,
              '支付详情': paymentDetails
            })

            // 验证后端行为是否符合预期
            const issues = []

            if (orderStatus === 'confirmed') {
              issues.push('订单状态被错误改为confirmed（应保持pending）')
            }

            if (Math.abs(deductedAmount - expectedAmount) > 0.01) {
              issues.push(`扣款金额错误：预期¥${expectedAmount}，实际¥${deductedAmount}`)
            }

            // 更新用户余额
            if (newBalance !== undefined) {
              console.log('💰 更新用户余额:', newBalance)
              userStore.updateUserCoin(newBalance)
            }

            // 触发全局事件，通知其他组件用户信息已更新
            window.dispatchEvent(new CustomEvent('userBalanceUpdated', {
              detail: {
                newBalance: newBalance,
                orderId: oid,
                amount: totalCostValue,
                actualDeducted: deductedAmount
              }
            }))

            if (issues.length > 0) {
              console.error('❌ 后端API存在以下问题:', issues)
              ElMessage.warning(`支付完成，但检测到问题：${issues.join('；')}`)
            } else {
              console.log('✅ 后端API行为完全正确')
              ElMessage.success('支付成功！订单创建完成，等待出租方确认。')
            }

            router.push('/orders/my-rentals')
            return
          } else {
            // 支付失败，取消订单
            await orderApi.cancelOrder(oid, '支付失败，自动取消订单')
            ElMessage.error(`支付失败：${payResp?.message || '未知错误'}，订单已取消`)
            return
          }
        } catch (payErr) {
          console.error('支付失败:', payErr)

          // 支付失败，取消订单
          try {
            await orderApi.cancelOrder(oid, '支付失败，自动取消订单')
          } catch (cancelErr) {
            console.error('取消订单失败:', cancelErr)
          }

          const errorMsg = payErr.response?.data?.message || payErr.message || '支付过程中出现错误'
          ElMessage.error(`支付失败：${errorMsg}，订单已自动取消`)
          return
        }
      } else {
        ElMessage.error('创建订单失败：未获取到订单ID')
      }
    } else {
      ElMessage.error(`创建订单失败：${response?.message || '未知错误'}`)
    }

    router.push('/orders')

  } catch (error) {
    if (error === 'cancel') {
      console.log('User cancelled rental')
    } else {
      console.error('Failed to create order:', error)
      ElMessage.error('创建订单失败，请稍后重试。')
    }
  }
}

// Handle contact with owner
const handleContact = async () => {
  // Check if user is logged in
  if (!userStore.userInfo || !userStore.userInfo.uid) {
    ElMessage.warning('在联系出租方前请先登录')
    router.push('/login')
    return
  }

  // Check if it's own item
  if (itemInfo.value.owner_id === userStore.userInfo.uid) {
    ElMessage.warning('不能联系自己')
    return
  }

  try {
    // Send initial inquiry message
    const response = await messageApi.sendItemInquiry({
      sender_uid: userStore.userInfo.uid,
      item_id: itemInfo.value.iid,
      item_owner_uid: itemInfo.value.owner_uid,
      message: '你好，我对' + itemInfo.value.title + '感兴趣，想了解更多信息。'
    })

    if (response && response.status === 'success') {
      ElMessage.success('消息已发送')
    }

    // Navigate to messages page
    router.push({
      path: '/messages',
      query: {
        userId: itemInfo.value.owner_id,
        userName: ownerInfo.value.username || 'Owner'
      }
    })
  } catch (error) {
    console.error('Error sending message:', error)
    ElMessage.error('发送消息失败，请稍后重试。')
  }
}

// Handle favorite
const handleFavorite = async () => {
  if (!userStore.isLoggedIn) {
    ElMessage.warning('请先登录')
    return
  }

  const uid = userStore.userInfo?.uid
  if (!uid) {
    ElMessage.error('无法获取用户信息，请重新登录')
    return
  }

  try {
    if (isFavorited.value) {
      // 已收藏 -> 取消收藏
      const response = await itemApi.removeFavorite(itemInfo.value.iid, uid)
      if (response && (response.status === 'success' || response.status === 204)) {
        isFavorited.value = false
        ElMessage.success('已取消收藏')
      } else {
        throw new Error(response?.message || '取消收藏失败')
      }
    } else {
      // 未收藏 -> 添加收藏
      const response = await itemApi.addFavorite(itemInfo.value.iid, uid)
      if (response && response.status === 'success') {
        isFavorited.value = true
        ElMessage.success('已添加到收藏')
      } else {
        throw new Error(response?.message || '收藏失败')
      }
    }
  } catch (error) {
    console.error('收藏操作失败:', error)
    ElMessage.error('收藏操作失败，请稍后重试')
  }
}

// Load data on component mount
onMounted(() => {
  loadItemDetail()
})
</script>

<style scoped>
.item-detail-page {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.breadcrumb-section {
  margin-bottom: 20px;
}

.detail-content {
  min-height: 400px;
}

/* 图片区域 */
.image-section {
  position: sticky;
  top: 20px;
}

.item-main-image {
  width: 100%;
  height: 400px;
  border-radius: 8px;
  margin-bottom: 10px;
}

.image-thumbnails {
  display: flex;
  gap: 8px;
  overflow-x: auto;
}

.thumbnail {
  width: 80px;
  height: 80px;
  border-radius: 4px;
  overflow: hidden;
  cursor: pointer;
  border: 2px solid transparent;
  transition: border-color 0.3s;
}

.thumbnail:hover,
.thumbnail.active {
  border-color: #409eff;
}

.thumbnail .el-image {
  width: 100%;
  height: 100%;
}

/* 信息区域 */
.info-section {
  padding-left: 20px;
}

.title-price {
  margin-bottom: 20px;
}

.item-title {
  font-size: 28px;
  font-weight: bold;
  margin-bottom: 10px;
  color: #303133;
}

.price-info {
  display: flex;
  align-items: center;
  gap: 20px;
}

.price {
  font-size: 24px;
  font-weight: bold;
  color: #e6a23c;
}

.deposit {
  font-size: 16px;
  color: #909399;
}

.status-section {
  margin-bottom: 20px;
  display: flex;
  align-items: center;
  gap: 15px;
}

.view-count {
  color: #909399;
  font-size: 14px;
}

.description-section,
.details-section {
  margin-bottom: 20px;
}

.description-section h3,
.details-section h3 {
  margin-bottom: 10px;
  color: #303133;
}

.description {
  line-height: 1.6;
  color: #606266;
}

.action-section {
  margin-top: 30px;
  padding: 20px;
  border: 1px solid #ebeef5;
  border-radius: 8px;
  background-color: #fafafa;
}

.rental-options {
  margin-bottom: 20px;
}

.total-cost {
  font-size: 18px;
  font-weight: bold;
  color: #e6a23c;
}

.action-buttons {
  display: flex;
  gap: 10px;
}

.total-cost {
  font-size: 20px;
  font-weight: bold;
  color: #f56c6c;
}

.price-display {
  font-size: 16px;
  font-weight: 500;
  color: #409eff;
}

.balance-sufficient {
  font-size: 16px;
  font-weight: 500;
  color: #67c23a;
}

.balance-insufficient {
  font-size: 16px;
  font-weight: 500;
  color: #f56c6c;
}

.balance-warning {
  margin-left: 8px;
  color: #e6a23c;
}

/* 出租方信息 */
.owner-section {
  margin-top: 30px;
}

.owner-info {
  display: flex;
  align-items: center;
  gap: 15px;
}

.owner-details {
  flex: 1;
}

.owner-details h4 {
  margin-bottom: 8px;
  color: #303133;
}

.owner-stats {
  display: flex;
  align-items: center;
  gap: 15px;
}

.member-since {
  color: #909399;
  font-size: 14px;
}

/* 评价区域 */
.reviews-section {
  margin-top: 30px;
}

.create-review-form {
  background-color: #f5f7fa;
  padding: 20px;
  border-radius: 8px;
  margin-bottom: 20px;
}

.create-review-form h4 {
  margin-bottom: 15px;
  color: #303133;
  font-weight: 600;
}

.review-item {
  margin-bottom: 20px;
  padding-bottom: 20px;
  border-bottom: 1px solid #ebeef5;
}

.review-item:last-child {
  border-bottom: none;
}

.review-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 10px;
}

.review-meta {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.reviewer-name {
  font-weight: bold;
  color: #303133;
}

.review-date {
  font-size: 12px;
  color: #909399;
}

.review-content {
  line-height: 1.6;
  color: #606266;
  margin-left: 52px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .detail-content .el-col {
    margin-bottom: 20px;
  }

  .info-section {
    padding-left: 0;
  }

  .action-buttons {
    flex-direction: column;
  }

  .owner-info {
    flex-direction: column;
    text-align: center;
  }
}
</style>