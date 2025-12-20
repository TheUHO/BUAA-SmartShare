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
      <!-- 第一部分：图片与基本信息 -->
      <el-row :gutter="24" class="top-section-row">
        <!-- 左侧：物品图片 (40%) -->
        <el-col :span="10">
          <div class="image-section">
            <div class="main-image" :class="{ 'has-thumbnails': imageList.length > 1 }">
              <el-image
                :src="currentImage"
                fit="cover"
                class="item-main-image"
                :preview-src-list="imageList"
                :initial-index="imageList.indexOf(currentImage)"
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

        <!-- 右侧：物品信息 (60%) -->
        <el-col :span="14">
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
          </div>
        </el-col>
      </el-row>

      <!-- 第二部分：出租方信息与租用操作 -->
      <el-row :gutter="24" class="bottom-section-row">
        <!-- 左侧：出租方信息 (40%) -->
        <el-col :span="10">
          <el-card class="owner-card compact-card">
            <template #header>
              <div class="card-header">
                <h3>出租方信息</h3>
              </div>
            </template>
            <div class="owner-info-horizontal">
              <el-avatar :size="56" :src="ownerInfo.avatar" />
              <div class="owner-details">
                <h4>{{ ownerInfo.username }}</h4>
                <div class="owner-stats">
                  <el-rate
                    v-model="ownerInfo.rating"
                    disabled
                    show-score
                    text-color="#ff9900"
                  />
                </div>
              </div>
              <div class="owner-meta-actions">
                <span class="member-since">注册: {{ formatDate(ownerInfo.created_at) }}</span>
                <el-button type="primary" @click="handleContact">发送消息</el-button>
              </div>
            </div>
          </el-card>
        </el-col>

        <!-- 右侧：租用操作 (60%) -->
        <el-col :span="14">
          <el-card class="action-card compact-card" v-if="itemInfo.status === 'available'">
            <template #header>
              <div class="card-header">
                <h3>租用操作</h3>
              </div>
            </template>
            <div class="action-section-compact">
              <el-form :model="rentalForm" label-position="top" class="compact-form">
                <el-row :gutter="20">
                  <!-- 租用表单左栏 -->
                  <el-col :span="12">
                    <el-row :gutter="10">
                      <el-col :span="24">
                        <el-form-item label="开始时间">
                          <el-date-picker
                            v-model="rentalForm.startDate"
                            type="date"
                            placeholder="开始日期"
                            :disabledDate="disabledDate"
                            style="width: 100%"
                          />
                        </el-form-item>
                      </el-col>
                      <el-col :span="24">
                        <el-form-item label="结束时间">
                          <el-date-picker
                            v-model="endDate"
                            type="date"
                            placeholder="结束日期"
                            disabled
                            style="width: 100%"
                          />
                        </el-form-item>
                      </el-col>
                    </el-row>
                    <el-row>
                      <el-col :span="24">
                        <el-form-item label="租用天数" class="no-margin-bottom">
                          <el-input-number
                            v-model="rentalForm.days"
                            :min="1"
                            :max="30"
                            controls-position="right"
                            style="width: 100%"
                          />
                        </el-form-item>
                      </el-col>
                    </el-row>
                  </el-col>
                  <!-- 租用表单右栏 -->
                  <el-col :span="12" class="price-summary-col-compact">
                    <div class="price-items-group">
                      <div class="price-item-small">
                        <span class="label">日租金</span>
                        <span class="value">¥{{ itemInfo.price }}</span>
                      </div>
                      <div class="price-item-small">
                        <span class="label">押金</span>
                        <span class="value">¥{{ itemInfo.deposit }}</span>
                      </div>
                      <div class="price-item-small total-small">
                        <span class="label">总计</span>
                        <span class="value total-cost-small">¥{{ totalCost }}</span>
                      </div>
                    </div>
                    <div class="action-buttons-row">
                      <el-button type="primary" size="large" @click="handleRent" class="rent-btn">
                        立即租用
                      </el-button>
                      <el-button
                        :type="isFavorited ? 'danger' : 'default'"
                        size="large"
                        @click="handleFavorite"
                        :icon="Star"
                        class="fav-btn"
                      >
                        {{ isFavorited ? '已收藏' : '收藏' }}
                      </el-button>
                    </div>
                  </el-col>
                </el-row>
              </el-form>
            </div>
          </el-card>
          <el-card class="action-card compact-card unavailable-card" v-else>
            <el-empty description="该物品目前不可租用" :image-size="60" />
          </el-card>
        </el-col>
      </el-row>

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

              <el-form-item label="匿名">
                <el-checkbox v-model="reviewForm.is_anonymous">匿名评价</el-checkbox>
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
                  <el-avatar :size="40" :src="review.is_anonymous ? null : review.reviewer_avatar">
                    {{ review.is_anonymous ? '匿' : (review.reviewer_name?.charAt(0) || '用') }}
                  </el-avatar>
                  <div class="review-meta">
                    <span class="reviewer-name">{{ review.is_anonymous ? '匿名用户' : (review.reviewer_name || '用户') }}</span>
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
import { Star } from '@element-plus/icons-vue'
import { itemApi, orderApi, reviewApi, messageApi, userApi } from '@/api'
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
  comment: '',
  is_anonymous: false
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
      let ownerAvatar = item.owner_avatar || `https://api.dicebear.com/7.x/avataaars/svg?seed=${item.owner_name}`
      let ownerName = item.owner_name || '出租方'
      let ownerCreatedAt = item.owner_created_at || '2023-09-01'

      try {
        const ownerResp = await userApi.getUserById(item.owner_uid)
        if (ownerResp?.data) {
          ownerAvatar = ownerResp.data.avatar_url || ownerResp.data.avatar || ownerAvatar
          ownerName = ownerResp.data.username || ownerName
          ownerCreatedAt = ownerResp.data.created_at || ownerCreatedAt
        }
      } catch (e) {
        console.warn('加载出租方信息失败，使用降级头像', e)
      }

      ownerInfo.value = {
        id: item.owner_uid,
        username: ownerName,
        avatar: ownerAvatar,
        rating: item.owner_rating || 4.5,
        created_at: ownerCreatedAt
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
      is_anonymous: !!reviewForm.value.is_anonymous
    }

    const response = await reviewApi.createReview(reviewData)

    if (response && response.status === 'success') {
      ElMessage.success('提交评价成功！')
      reviewForm.value = { rating: 5, comment: '', is_anonymous: false }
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

  try {
    // 显示租用确认弹窗
    const { value: rentalData } = await ElMessageBox.prompt(
      '',
      '确认租用',
      {
        confirmButtonText: '确认',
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
            <p style="margin: 8px 0; color: #E6A23C; font-size: 16px; font-weight: bold;"><strong>总费用：</strong>¥${totalCost.value}</p>
            <p style="margin-top: 15px; color: #909399; font-size: 13px;">如有备注请在下方填写，否则可留空</p>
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
      remark: rentalData || ''
    }

    // Call create order API
    const response = await orderApi.createOrder(orderData)

    if (response && response.status === 'success') {
      // 更新余额
      const renterCoin = response.balances?.renter_coin
      if (typeof renterCoin === 'number') {
        userStore.updateUserCoin(renterCoin)
      }

      // 延迟后完整刷新用户信息，确保 Profile 页面获取最新数据
      setTimeout(() => {
        userStore.refreshUserInfo()
      }, 300)

      ElMessage.success('订单创建并支付成功！等待出租方确认。')
      router.push('/orders')
    } else {
      ElMessage.error('创建订单失败，请稍后重试。')
    }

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
  max-width: 1600px;
  margin: 0 auto;
  padding: 20px;
}

.breadcrumb-section {
  margin-bottom: 20px;
}

.detail-content {
  min-height: 400px;
}

.top-section-row {
  margin-bottom: 30px;
  display: flex;
  height: 560px; /* 固定高度以确保左右对齐 */
}

/* 图片区域 */
.image-section {
  height: 100%;
  display: flex;
  flex-direction: column;
  gap: 12px; /* 使用 gap 替代 margin-bottom 确保间距不重叠 */
}

.main-image {
  flex: 1;
  min-height: 0;
  overflow: hidden;
  border-radius: 8px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.item-main-image {
  width: 100%;
  height: 100%;
  max-height: 556px;
}

.has-thumbnails .item-main-image {
  max-height: 470px; /* 有缩略图时设置绝对高度 */
}

.image-thumbnails {
  height: 72px;
  display: flex;
  gap: 10px;
  overflow-x: auto;
  flex-shrink: 0;
  scrollbar-width: none; /* Firefox */
  -ms-overflow-style: none; /* IE 10+ */
}

.image-thumbnails::-webkit-scrollbar {
  display: none; /* Chrome, Safari, Opera */
}

.thumbnail {
  flex-shrink: 0;
  width: 72px; /* 增加宽度以匹配高度 */
  height: 72px; /* 撑满容器高度 */
  border-radius: 4px;
  overflow: hidden;
  cursor: pointer;
  border: 2px solid transparent;
  transition: all 0.3s;
  box-sizing: border-box;
}

.thumbnail:hover,
.thumbnail.active {
  border-color: #409eff;
  transform: translateY(-2px);
}

.thumbnail .el-image {
  width: 100%;
  height: 100%;
}

/* 信息区域 */
.info-section {
  height: 100%; /* 撑满父容器高度 */
  display: flex;
  flex-direction: column;
  background: #fff;
  padding: 25px;
  border-radius: 8px;
  border: 1px solid #ebeef5;
  box-sizing: border-box;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.title-price {
  margin-bottom: 15px;
  border-bottom: 1px solid #f0f2f5;
  padding-bottom: 12px;
}

.item-title {
  font-size: 24px;
  font-weight: bold;
  margin-bottom: 12px;
  color: #303133;
  line-height: 1.3;
}

.price-info {
  display: flex;
  align-items: baseline;
  gap: 15px;
}

.price {
  font-size: 26px;
  font-weight: bold;
  color: #f56c6c;
}

.deposit {
  font-size: 14px;
  color: #909399;
}

.status-section {
  margin-bottom: 15px;
  display: flex;
  align-items: center;
  gap: 12px;
}

.view-count {
  color: #909399;
  font-size: 13px;
}

.description-section {
  margin-bottom: 15px;
  flex: 1;
  overflow-y: auto;
  padding-right: 8px;
}

.description-section h3,
.details-section h3 {
  font-size: 15px;
  margin-bottom: 10px;
  color: #303133;
  position: relative;
  padding-left: 12px;
}

.description-section h3::before,
.details-section h3::before {
  content: '';
  position: absolute;
  left: 0;
  top: 50%;
  transform: translateY(-50%);
  width: 3px;
  height: 14px;
  background-color: #409eff;
  border-radius: 2px;
}

.description {
  line-height: 1.7;
  color: #606266;
  font-size: 14px;
}

.details-section {
  margin-top: auto;
}

/* 下方区域压缩 */
.bottom-section-row {
  margin-bottom: 20px;
  display: flex;
  align-items: stretch;
}

.bottom-section-row .el-col {
  display: flex;
}

.compact-card {
  width: 100%;
  display: flex;
  flex-direction: column;
}

.compact-card :deep(.el-card__header) {
  padding: 10px 15px;
  border-bottom: 1px solid #f0f2f5;
}

.compact-card :deep(.el-card__body) {
  padding: 12px 15px;
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.card-header h3 {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
}

.owner-info-horizontal {
  display: flex;
  align-items: center;
  gap: 15px;
}

.owner-details {
  flex: 1;
}

.owner-details h4 {
  font-size: 16px;
  margin: 0 0 5px 0;
  color: #303133;
}

.owner-stats {
  display: flex;
  align-items: center;
}

.owner-meta-actions {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 6px;
}

.member-since {
  color: #909399;
  font-size: 12px;
}

.action-section-compact {
  width: 100%;
}

.compact-form :deep(.el-form-item) {
  margin-bottom: 12px;
}

.compact-form :deep(.el-form-item__label) {
  padding-bottom: 4px;
  font-size: 13px;
  line-height: 1;
}

.no-margin-bottom {
  margin-bottom: 0 !important;
}

.price-summary-col-compact {
  border-left: 1px solid #f0f2f5;
  padding-left: 20px !important;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.price-items-group {
  margin-bottom: 10px;
}

.price-item-small {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 6px;
  font-size: 13px;
}

.price-item-small .label {
  color: #909399;
}

.price-item-small .value {
  font-weight: 500;
  color: #f56c6c; /* 金额计算颜色变为红色 */
}

.total-small {
  margin-top: 8px;
  padding-top: 8px;
  border-top: 1px dashed #ebeef5;
}

.total-small .label {
  font-weight: bold;
  color: #303133;
  font-size: 14px;
}

.total-cost-small {
  font-size: 20px;
  font-weight: bold;
  color: #f56c6c;
}

.action-buttons-row {
  display: flex;
  gap: 8px;
  margin-top: 5px;
}

.rent-btn {
  flex: 2;
}

.fav-btn {
  flex: 1;
}

.unavailable-card {
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: #f5f7fa;
  min-height: 140px;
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