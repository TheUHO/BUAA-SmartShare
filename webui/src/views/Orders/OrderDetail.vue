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
            :src="getOrderImage(order)"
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
                  {{ formatDateTime(order.end_time) }}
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

          <!-- 已确认状态的操作（只有租客可以开始租用） -->
          <el-button
            v-if="order.status === 'confirmed' && order.renter_uid === userStore.userInfo?.uid"
            type="success"
            :loading="processing"
            @click="handleStartRental"
          >
            开始租用
          </el-button>

          <!-- 进行中状态的操作（只有租客可以确认归还） -->
          <el-button
            v-if="order.status === 'in_progress' && order.renter_uid === userStore.userInfo?.uid"
            type="warning"
            :loading="processing"
            @click="handleCompleteReturn"
          >
            完成归还
          </el-button>

          <!-- 已完成订单可以申请仲裁 -->
          <el-button
            v-if="canApplyArbitration()"
            type="danger"
            :loading="processing"
            @click="handleApplyArbitration"
          >
            申请仲裁
          </el-button>

          <!-- 通用操作 -->
          <el-button @click="goBack">返回列表</el-button>
        </div>
      </el-card>

      <el-empty v-else-if="!loading" description="订单不存在或已被删除" />
    </div>

    <!-- 仲裁申请对话框 -->
    <el-dialog
      v-model="arbitrationDialogVisible"
      title="申请仲裁"
      width="600px"
      :close-on-click-modal="false"
    >
      <el-form
        :model="arbitrationForm"
        label-width="100px"
        @submit.prevent="submitArbitration"
      >
        <el-form-item label="争议原因" required>
          <el-input
            v-model="arbitrationForm.dispute_reason"
            type="textarea"
            :rows="4"
            placeholder="请详细描述争议原因..."
            maxlength="500"
            show-word-limit
          />
        </el-form-item>

        <el-form-item label="证据材料">
          <div class="evidence-section">
            <el-upload
              class="evidence-uploader"
              :auto-upload="false"
              :show-file-list="false"
              accept="image/*"
              :disabled="uploadingEvidence"
              :on-change="handleFileChange"
            >
              <el-button
                type="primary"
                :loading="uploadingEvidence"
                :disabled="uploadingEvidence"
              >
                <el-icon v-if="!uploadingEvidence"><Plus /></el-icon>
                {{ uploadingEvidence ? '上传中...' : '上传证据图片' }}
              </el-button>
            </el-upload>

            <div class="upload-tips">
              <p>支持 JPG、PNG、GIF、WebP 格式，文件大小不超过 5MB</p>
            </div>

            <div v-if="arbitrationForm.evidence_urls.length > 0" class="evidence-list">
              <h4>已上传的证据：</h4>
              <div
                v-for="(url, index) in arbitrationForm.evidence_urls"
                :key="index"
                class="evidence-item"
              >
                <div class="evidence-preview">
                  <img :src="url" alt="证据图片" class="evidence-image" />
                  <div class="evidence-info">
                    <el-link :href="url" target="_blank" type="primary" class="evidence-link">
                      查看原图
                    </el-link>
                  </div>
                </div>
                <el-button
                  type="danger"
                  size="small"
                  @click="removeEvidence(index)"
                >
                  删除
                </el-button>
              </div>
            </div>
          </div>
        </el-form-item>
      </el-form>

      <template #footer>
        <span class="dialog-footer">
          <el-button @click="arbitrationDialogVisible = false">取消</el-button>
          <el-button
            type="danger"
            :loading="processing"
            @click="submitArbitration"
          >
            提交仲裁
          </el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ArrowLeft, Plus } from '@element-plus/icons-vue'
import { orderApi, arbitrationApi, uploadApi } from '@/api'
import { useUserStore } from '@/store/user'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

// 响应式数据
const loading = ref(true)
const processing = ref(false)
const order = ref(null)

// 仲裁相关数据
const arbitrationDialogVisible = ref(false)
const arbitrationForm = ref({
  dispute_reason: '',
  evidence_urls: []
})
const uploadingEvidence = ref(false)

// 获取订单ID
const oid = route.params.oid

// 方法
const goBack = () => {
  // 根据用户角色返回对应的订单列表页面
  const uid = userStore.userInfo?.uid
  if (order.value && uid) {
    // 判断当前用户是租客还是物主
    if (order.value.renter_uid === uid) {
      // 租客：返回我的租赁
      router.push('/orders/my-rentals')
    } else {
      // 物主：返回我的出租
      router.push('/orders/my-leases')
    }
  } else {
    // 默认返回订单列表
    router.push('/orders')
  }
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
    pending: 'warning',      // 橙色 - 待确认
    confirmed: 'primary',   // 蓝色 - 已确认
    in_progress: 'success',  // 绿色 - 进行中
    completed: 'info',      // 灰色 - 已完成
    cancelled: 'info',      // 灰色 - 已取消
    dispute: 'danger'       // 红色 - 进入仲裁
  }
  return statusMap[status] || 'info'
}

const getOrderImage = (ord) => {
  try {
    if (ord?.item_image_urls) {
      const parsed = typeof ord.item_image_urls === 'string'
        ? JSON.parse(ord.item_image_urls)
        : ord.item_image_urls
      if (Array.isArray(parsed) && parsed.length > 0) {
        return parsed[0]
      }
    }
  } catch (e) {
    console.warn('解析订单图片失败', e)
  }

  if (ord?.item_image) return ord.item_image
  if (ord?.image_url) return ord.image_url

  return '/placeholder.jpg'
}

const getStatusText = (status) => {
  const statusMap = {
    pending: '待确认',
    confirmed: '已确认',
    in_progress: '进行中',
    completed: '已完成',
    cancelled: '已取消',
    dispute: '进入仲裁'
  }
  return statusMap[status] || status
}

// 检查用户是否可以申请仲裁
const canApplyArbitration = () => {
  if (!order.value || !userStore.userInfo) return false

  // 只能对已完成订单申请仲裁，或者已处于dispute状态但没有仲裁记录
  if (order.value.status !== 'completed' && order.value.status !== 'dispute') return false

  // 必须是订单的参与者（租客或物主）
  const uid = userStore.userInfo.uid
  const isParticipant = order.value.renter_uid === uid || order.value.owner_uid === uid

  if (!isParticipant) return false

  // 如果订单状态是dispute，说明已有仲裁记录，不能再次申请
  if (order.value.status === 'dispute') return false

  return true
}

// 获取对方用户ID
const getOtherPartyUid = () => {
  if (!order.value || !userStore.userInfo) return null

  const uid = userStore.userInfo.uid
  if (order.value.renter_uid === uid) {
    return order.value.owner_uid
  } else if (order.value.owner_uid === uid) {
    return order.value.renter_uid
  }
  return null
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

// 仲裁相关方法
const handleApplyArbitration = () => {
  arbitrationForm.value = {
    dispute_reason: '',
    evidence_urls: []
  }
  arbitrationDialogVisible.value = true
}

const handleFileChange = async (file) => {
  // 获取原始文件对象
  const rawFile = file.raw

  // 验证文件类型
  const allowedTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/gif', 'image/webp']
  if (!allowedTypes.includes(rawFile.type)) {
    ElMessage.error('只支持 JPG、PNG、GIF、WebP 格式的图片')
    return false
  }

  // 验证文件大小（5MB）
  const maxSize = 5 * 1024 * 1024
  if (rawFile.size > maxSize) {
    ElMessage.error('图片大小不能超过 5MB')
    return false
  }

  try {
    uploadingEvidence.value = true
    const response = await uploadApi.uploadImage(rawFile)

    if (response.status === 'success' && response.data.url) {
      arbitrationForm.value.evidence_urls.push(response.data.url)
      ElMessage.success('图片上传成功')
      return true
    } else {
      ElMessage.error('图片上传失败')
      return false
    }
  } catch (error) {
    console.error('上传证据失败:', error)
    ElMessage.error('上传失败，请重试')
    return false
  } finally {
    uploadingEvidence.value = false
  }
}

const removeEvidence = (index) => {
  arbitrationForm.value.evidence_urls.splice(index, 1)
}

const submitArbitration = async () => {
  if (!arbitrationForm.value.dispute_reason.trim()) {
    ElMessage.error('请填写争议原因')
    return
  }

  try {
    await ElMessageBox.confirm('确定要提交仲裁申请吗？', '申请仲裁', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })

    processing.value = true

    const respondentUid = getOtherPartyUid()
    if (!respondentUid) {
      ElMessage.error('无法确定被申请人信息')
      return
    }

    const arbitrationData = {
      oid: order.value.oid,
      applicant_uid: userStore.userInfo.uid,
      respondent_uid: respondentUid,
      dispute_reason: arbitrationForm.value.dispute_reason.trim(),
      evidence_urls: arbitrationForm.value.evidence_urls
    }

    const response = await arbitrationApi.createArbitration(arbitrationData)

    if (response.status === 'success') {
      ElMessage.success('仲裁申请已提交，等待管理员处理')
      arbitrationDialogVisible.value = false

      // 刷新订单数据（状态可能会变为dispute）
      await loadOrderDetail()
    } else {
      ElMessage.error(response.message || '提交仲裁申请失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('提交仲裁申请失败:', error)
      ElMessage.error(error?.response?.data?.message || error?.message || '提交仲裁申请失败')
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

.contact-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 12px;
}

.contact-item {
  display: flex;
  justify-content: space-between;
  padding: 8px 0;
}

.contact-item label {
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

/* 仲裁对话框样式 */
.evidence-section {
  width: 100%;
}

.evidence-uploader {
  margin-bottom: 12px;
}

.upload-tips {
  margin-bottom: 16px;
}

.upload-tips p {
  color: #909399;
  font-size: 12px;
  margin: 0;
  line-height: 1.4;
}

.evidence-list {
  border: 1px solid #dcdfe6;
  border-radius: 6px;
  padding: 12px;
  background: #fafafa;
}

.evidence-list h4 {
  margin: 0 0 12px 0;
  font-size: 14px;
  color: #606266;
  font-weight: 600;
}

.evidence-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 0;
  border-bottom: 1px solid #f0f0f0;
}

.evidence-item:last-child {
  border-bottom: none;
}

.evidence-preview {
  display: flex;
  align-items: center;
  gap: 12px;
  flex: 1;
}

.evidence-image {
  width: 60px;
  height: 60px;
  object-fit: cover;
  border-radius: 6px;
  border: 1px solid #dcdfe6;
}

.evidence-info {
  flex: 1;
}

.evidence-link {
  font-size: 14px;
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
