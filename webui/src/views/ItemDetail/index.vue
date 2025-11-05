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
              <p class="description">{{ itemInfo.description }}</p>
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
                </el-form>
              </div>
              <div class="action-buttons">
                <el-button type="primary" size="large" @click="handleRent">
                  立即租用
                </el-button>
                <el-button size="large" @click="handleContact">
                  联系出租方
                </el-button>
                <el-button size="large" @click="handleFavorite">
                  <el-icon><Star /></el-icon>
                  收藏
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
          <div class="reviews-list">
            <div
              v-for="review in reviews"
              :key="review.id"
              class="review-item"
            >
              <div class="review-header">
                <el-avatar :size="40" :src="review.user.avatar" />
                <div class="review-meta">
                  <span class="reviewer-name">{{ review.user.username }}</span>
                  <el-rate v-model="review.rating" disabled size="small" />
                  <span class="review-date">{{ formatDate(review.created_at) }}</span>
                </div>
              </div>
              <p class="review-content">{{ review.content }}</p>
            </div>
            <el-empty v-if="reviews.length === 0" description="暂无评价" />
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
import { itemApi, orderApi } from '@/api'
import { useAppStore } from '@/store/app'
import { useUserStore } from '@/store/user'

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
    
    console.log('正在加载物品详情，ID:', itemId)
    
    // 调用真实API获取物品详情
    const response = await itemApi.getItemById(itemId)
    console.log('物品详情API响应:', response)
    
    if (response && response.data) {
      // 处理后端返回的数据
      const item = response.data
      
      itemInfo.value = {
        id: item.iid,
        title: item.title,
        price: parseFloat(item.daily_rent), // 后端返回daily_rent字段
        deposit: parseFloat(item.deposit),
        status: item.status,
        condition: item.condition || '未说明',
        description: item.description,
        location: item.location || item.campus, // 优先使用location，回退到campus
        view_count: item.view_count || 0,
        created_at: item.created_at,
        category_id: item.cid, // 后端返回cid字段
        owner_id: item.owner_uid // 后端返回owner_uid字段
      }
      
      // 设置分类名称
      categoryName.value = item.category_name || '未分类'
      
      // 设置图片（如果后端有图片数据）
      if (item.image_urls && item.image_urls.length > 0) {
        imageList.value = item.image_urls
        currentImage.value = item.image_urls[0]
      } else {
        // 使用默认图片
        imageList.value = ['/src/assets/images/item-placeholder.jpg']
        currentImage.value = imageList.value[0]
      }
      
      // 设置出租方信息
      ownerInfo.value = {
        id: item.owner_uid,
        username: item.owner_name || '物品所有者',
        avatar: '/src/assets/images/avatar-default.png',
        rating: 4.5, // TODO: 从用户API获取真实评分
        created_at: '2023-09-01' // TODO: 从用户API获取真实注册时间
      }
      
      // TODO: 获取评价信息（需要调用评价API）
      reviews.value = []
      
      ElMessage.success('✅ 物品详情加载成功（真实API数据）')
      
    } else {
      throw new Error('API返回数据格式错误')
    }
    
  } catch (error) {
    console.error('加载物品详情失败:', error)
    
    // 如果API失败，回退到模拟数据
    console.log('API加载失败，使用模拟数据')
    
    itemInfo.value = {
      id: route.params.id,
      title: '苹果 MacBook Pro 13寸',
      price: 50,
      deposit: 1000,
      status: 'available',
      condition: '九成新',
      description: '2022款 MacBook Pro，配置优秀，适合开发和设计工作。包装完整，配件齐全。',
      location: '北京航空航天大学',
      view_count: 128,
      created_at: '2024-01-15',
      category_id: 1,
      owner_id: 2
    }
    
    ownerInfo.value = {
      id: 2,
      username: '张同学',
      avatar: '/src/assets/images/avatar-default.png',
      rating: 4.8,
      created_at: '2023-09-01'
    }
    
    imageList.value = [
      '/src/assets/images/macbook-1.jpg',
      '/src/assets/images/macbook-2.jpg',
      '/src/assets/images/macbook-3.jpg'
    ]
    
    currentImage.value = imageList.value[0]
    categoryName.value = '数码产品'
    
    reviews.value = [
      {
        id: 1,
        user: { username: '李同学', avatar: '/src/assets/images/avatar-default.png' },
        rating: 5,
        content: '物品状态很好，出租方很负责任，推荐！',
        created_at: '2024-01-20'
      }
    ]
    
    ElMessage.warning('使用模拟数据（API连接失败）')
    
  } finally {
    loading.value = false
  }
}

// 处理租用
const handleRent = async () => {
  // 检查用户是否登录
  if (!userStore.isLoggedIn) {
    ElMessage.warning('请先登录')
    router.push('/login')
    return
  }

  // 检查是否为自己的物品
  if (itemInfo.value.owner_uid === userStore.userInfo?.uid) {
    ElMessage.warning('不能租用自己的物品')
    return
  }

  try {
    // 显示租期选择对话框
    const { value: rentalData } = await ElMessageBox.prompt(
      `请确认租用信息：\n物品：${itemInfo.value.title}\n日租金：¥${itemInfo.value.price}/天\n押金：¥${itemInfo.value.deposit}\n租用天数：${rentalForm.value.days}天\n总费用：¥${totalCost.value}`,
      '确认租用',
      {
        confirmButtonText: '确定租用',
        cancelButtonText: '取消',
        inputType: 'textarea',
        inputPlaceholder: '请输入备注（可选）',
        inputValidator: () => true
      }
    )

    // 创建订单数据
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

    // 调用创建订单API
    const response = await orderApi.createOrder(orderData)
    
    ElMessage.success('租用申请已提交，请等待出租方确认')
    router.push('/orders')

  } catch (error) {
    if (error === 'cancel') {
      console.log('用户取消租用')
    } else {
      console.error('创建订单失败:', error)
      ElMessage.error('订单创建失败，请稍后重试')
    }
  }
}

// 处理联系出租方
const handleContact = () => {
  // 检查用户是否已登录
  if (!userStore.userInfo || !userStore.userInfo.uid) {
    ElMessage.warning('请先登录后再联系出租方')
    router.push('/login')
    return
  }
  
  // 检查是否是自己的物品
  if (itemInfo.value.owner_id === userStore.userInfo.uid) {
    ElMessage.warning('不能联系自己')
    return
  }
  
  // 跳转到消息页面，传递出租方信息
  router.push({
    path: '/messages',
    query: {
      userId: itemInfo.value.owner_id,
      userName: ownerInfo.value.username || '出租方'
    }
  })
}

// 处理收藏
const handleFavorite = () => {
  // TODO: 调用收藏API
  ElMessage.success('已添加到收藏')
}

// 组件挂载时加载数据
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