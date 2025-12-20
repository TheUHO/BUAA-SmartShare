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
                <el-checkbox v-model="ownerSelectAll" @change="toggleOwnerSelectAll" style="margin-right:12px;">全选</el-checkbox>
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

            <!-- 分页 -->
            <div class="pagination-container" style="margin-top: 20px; display: flex; justify-content: center;">
              <el-pagination
                v-model:current-page="requestsPage"
                v-model:page-size="requestsPageSize"
                :total="requestsTotal"
                layout="total, prev, pager, next"
                background
                @current-change="handleRequestsPageChange"
              />
            </div>
          </div>
        </el-card>
      </div>

      <!-- 我的出租（作为物主的已确认订单） -->
      <div v-else-if="currentTab === 'my-leases'">
        <!-- 订单状态标签 -->
        <el-tabs v-model="leasesTab" class="orders-tabs">
          <el-tab-pane label="全部订单" name="all"></el-tab-pane>
          <el-tab-pane label="已确认" name="confirmed"></el-tab-pane>
          <el-tab-pane label="进行中" name="active"></el-tab-pane>
          <el-tab-pane label="已完成" name="completed"></el-tab-pane>
          <el-tab-pane label="已取消" name="cancelled"></el-tab-pane>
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
            </div>

            <div class="order-footer">
              <div class="order-actions">
                <!-- 作为物主的操作 -->
                <el-button
                  v-if="isStatus(order, 'active')"
                  size="small"
                  @click="contactRenter(order)"
                >
                  联系租客
                </el-button>
                <el-button
                  v-if="canApplyArbitration(order)"
                  size="small"
                  type="danger"
                  @click="handleApplyArbitration(order)"
                >
                  申请仲裁
                </el-button>
                <el-button size="small" @click="viewOrderDetail(order)">查看详情</el-button>
              </div>
              <span class="create-time">创建时间: {{ formatDateTime(order.created_at) }}</span>
            </div>
          </div>

          <el-empty
            v-if="filteredLeases.length === 0"
            description="暂无订单"
            :image-size="120"
          />

          <!-- 分页 -->
          <div v-if="leasesTotal > 0" class="pagination-container" style="margin-top: 20px; display: flex; justify-content: center;">
            <el-pagination
              v-model:current-page="leasesPage"
              v-model:page-size="leasesPageSize"
              :total="leasesTotal"
              layout="total, prev, pager, next"
              background
              @current-change="handleLeasesPageChange"
            />
          </div>
        </div>
      </div>

      <!-- 我的租赁（作为租客的订单） -->
      <div v-else-if="currentTab === 'my-rentals'">
        <!-- 订单状态标签 -->
        <el-tabs v-model="ordersTab" class="orders-tabs">
          <el-tab-pane label="全部订单" name="all"></el-tab-pane>
          <el-tab-pane label="待支付" name="pending"></el-tab-pane>
          <el-tab-pane label="进行中" name="active"></el-tab-pane>
          <el-tab-pane label="已完成" name="completed"></el-tab-pane>
          <el-tab-pane label="已取消" name="cancelled"></el-tab-pane>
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
                <div v-if="isStatus(order, 'pending') && isPaid(order)" class="price-item" style="margin-top:6px;">
                  <span>已支付租金</span>
                  <span class="amount" style="color:#67c23a;">¥{{ parseFloat(order.total_rent || 0) }}</span>
                </div>
                <div v-if="isStatus(order, 'pending') && isPaid(order)" class="price-item">
                  <span>押金冻结</span>
                  <span class="amount" style="color:#E6A23C;">¥{{ parseFloat(order.deposit_frozen || order.deposit || 0) }}</span>
                </div>
              </div>
            </div>

            <div class="order-footer">
              <div class="order-actions">
                <!-- 作为租客的操作 -->
                <template v-if="isStatus(order, 'pending')">
                  <el-button
                    v-if="!isPaid(order)"
                    size="small"
                    type="primary"
                    @click="payOrder(order)"
                  >
                    立即支付
                  </el-button>
                  <el-tag v-else type="success">已支付，等待物主确认</el-tag>
                </template>
                <el-button
                  v-if="isStatus(order, 'pending')"
                  size="small"
                  type="danger"
                  @click="cancelOrder(order)"
                >
                  取消订单
                </el-button>
                <el-button
                  v-if="isStatus(order, 'confirmed')"
                  size="small"
                  type="success"
                  @click="startOrder(order)"
                >
                  开始租用
                </el-button>
                <el-button
                  v-if="isStatus(order, 'active')"
                  size="small"
                  type="success"
                  @click="completeOrder(order)"
                >
                  确认归还
                </el-button>
                <el-button
                  v-if="isStatus(order, 'completed') && !order.reviewed"
                  size="small"
                  @click="reviewOrder(order)"
                >
                  评价
                </el-button>
                <el-button
                  v-if="isStatus(order, 'active')"
                  size="small"
                  @click="contactOwner(order)"
                >
                  联系出租方
                </el-button>
                <el-button
                  v-if="canApplyArbitration(order)"
                  size="small"
                  type="danger"
                  @click="handleApplyArbitration(order)"
                >
                  申请仲裁
                </el-button>
                <el-button size="small" @click="viewOrderDetail(order)">查看详情</el-button>
              </div>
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

          <!-- 分页 -->
          <div v-if="rentalsTotal > 0" class="pagination-container" style="margin-top: 20px; display: flex; justify-content: center;">
            <el-pagination
              v-model:current-page="rentalsPage"
              v-model:page-size="rentalsPageSize"
              :total="rentalsTotal"
              layout="total, prev, pager, next"
              background
              @current-change="handleRentalsPageChange"
            />
          </div>
        </div>
      </div>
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
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { useUserStore } from '@/store/user'
import { orderApi, reviewApi, messageApi, arbitrationApi, uploadApi } from '@/api'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

// 响应式数据
const myOrders = ref([])
const selectedPendingIds = ref([])
const ownerSelectAll = ref(false)
const loadingOrders = ref(false)
const ordersTab = ref('all')
const leasesTab = ref('all')

// 分页相关
const rentalsPage = ref(1)
const rentalsTotal = ref(0)
const rentalsPageSize = ref(10)

const leasesPage = ref(1)
const leasesTotal = ref(0)
const leasesPageSize = ref(10)

const requestsPage = ref(1)
const requestsTotal = ref(0)
const requestsPageSize = ref(10)

// 仲裁相关数据
const arbitrationDialogVisible = ref(false)
const arbitrationForm = ref({
  dispute_reason: '',
  evidence_urls: []
})
const uploadingEvidence = ref(false)
const currentOrder = ref(null)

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
  return myOrders.value.filter(order => order.owner_uid === uid && getNormalizedStatus(order) !== 'pending')
})

// 物主的pending请求
const ownerPendingRequests = computed(() => {
  const uid = userStore.userInfo?.uid
  if (!uid) return []
  return myOrders.value.filter(o => getNormalizedStatus(o) === 'pending' && o.owner_uid === uid)
})

// 订单状态分类（我的租赁）
const pendingOrders = computed(() => myRentalOrders.value.filter(order => getNormalizedStatus(order) === 'pending'))
const activeOrders = computed(() => myRentalOrders.value.filter(order => getNormalizedStatus(order) === 'active'))
const completedOrders = computed(() => myRentalOrders.value.filter(order => getNormalizedStatus(order) === 'completed'))
const cancelledOrders = computed(() => myRentalOrders.value.filter(order => getNormalizedStatus(order) === 'cancelled'))

const filteredOrders = computed(() => {
  const orders = myRentalOrders.value
  if (ordersTab.value === 'all') return orders
  return orders.filter(order => getNormalizedStatus(order) === ordersTab.value)
})

// 出租订单状态分类
const confirmedLeases = computed(() => myLeaseOrders.value.filter(order => getNormalizedStatus(order) === 'confirmed'))
const activeLeases = computed(() => myLeaseOrders.value.filter(order => getNormalizedStatus(order) === 'active'))
const completedLeases = computed(() => myLeaseOrders.value.filter(order => getNormalizedStatus(order) === 'completed'))
const cancelledLeases = computed(() => myLeaseOrders.value.filter(order => getNormalizedStatus(order) === 'cancelled'))

const filteredLeases = computed(() => {
  const orders = myLeaseOrders.value
  if (leasesTab.value === 'all') return orders
  if (leasesTab.value === 'active') {
    return orders.filter(order => getNormalizedStatus(order) === 'active')
  }
  return orders.filter(order => getNormalizedStatus(order) === leasesTab.value)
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
  return dateTimeStr.replace('T', ' ').substring(0, 16)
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

// 统一订单状态，兜底处理后端返回为空或拼写错误（如 padding）、支付未完成等情况
const normalizeStatus = (status) => {
  const normalized = (status || '').toString().toLowerCase()
  if (!normalized) return 'pending'

  const map = {
    padding: 'pending',
    payment_required: 'pending',
    in_progress: 'active'
  }

  return map[normalized] || normalized
}

const getNormalizedStatus = (order) => normalizeStatus(order?.status)
const isStatus = (order, ...statuses) => statuses.includes(getNormalizedStatus(order))
const isPaid = (order) => {
  // 依据是否存在押金冻结或后端标记来判断已支付
  const frozen = parseFloat(order?.deposit_frozen ?? 0)
  return frozen > 0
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
  if (currentTab.value === 'rental-requests') {
    await loadRequests()
  } else if (currentTab.value === 'my-leases') {
    await loadLeases()
  } else {
    await loadRentals()
  }
}

const loadRentals = async () => {
  try {
    if (!userStore.userInfo?.uid) return
    loadingOrders.value = true
    const params = {
      role: 'renter',
      limit: rentalsPageSize.value,
      offset: (rentalsPage.value - 1) * rentalsPageSize.value
    }
    if (ordersTab.value !== 'all') {
      params.status = ordersTab.value
    }
    const resp = await orderApi.getUserOrders(userStore.userInfo.uid, params)
    myOrders.value = resp.data || []
    rentalsTotal.value = resp.total || 0
  } catch (error) {
    console.error('加载租赁订单失败:', error)
    ElMessage.error('加载订单数据失败')
  } finally {
    loadingOrders.value = false
  }
}

const loadLeases = async () => {
  try {
    if (!userStore.userInfo?.uid) return
    loadingOrders.value = true
    const params = {
      role: 'owner',
      limit: leasesPageSize.value,
      offset: (leasesPage.value - 1) * leasesPageSize.value
    }
    if (leasesTab.value !== 'all') {
      params.status = leasesTab.value
    }
    const resp = await orderApi.getUserOrders(userStore.userInfo.uid, params)
    myOrders.value = resp.data || []
    leasesTotal.value = resp.total || 0
  } catch (error) {
    console.error('加载出租订单失败:', error)
    ElMessage.error('加载订单数据失败')
  } finally {
    loadingOrders.value = false
  }
}

const loadRequests = async () => {
  try {
    if (!userStore.userInfo?.uid) return
    loadingOrders.value = true
    const params = {
      role: 'owner',
      status: 'pending',
      limit: requestsPageSize.value,
      offset: (requestsPage.value - 1) * requestsPageSize.value
    }
    const resp = await orderApi.getUserOrders(userStore.userInfo.uid, params)
    myOrders.value = resp.data || []
    requestsTotal.value = resp.total || 0
  } catch (error) {
    console.error('加载申请失败:', error)
    ElMessage.error('加载订单数据失败')
  } finally {
    loadingOrders.value = false
  }
}

const handleRentalsPageChange = (page) => {
  rentalsPage.value = page
  loadRentals()
}

const handleLeasesPageChange = (page) => {
  leasesPage.value = page
  loadLeases()
}

const handleRequestsPageChange = (page) => {
  requestsPage.value = page
  loadRequests()
}

// 监听标签切换
watch(ordersTab, () => {
  rentalsPage.value = 1
  loadRentals()
})

watch(leasesTab, () => {
  leasesPage.value = 1
  loadLeases()
})

watch(currentTab, () => {
  loadMyOrders()
})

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

    const resp = await orderApi.cancelOrder(order.oid)
    order.status = 'cancelled'
    ElMessage.success('订单已取消')
    const isRenter = userStore.userInfo?.uid === order.renter_uid
    const renterCoin = resp?.balances?.renter_coin
    const ownerCoin = resp?.balances?.owner_coin
    const newCoin = isRenter ? renterCoin : ownerCoin
    if (typeof newCoin === 'number') {
      userStore.updateUserCoin(newCoin)
    }

    // 延迟后完整刷新用户信息
    setTimeout(() => {
      userStore.refreshUserInfo()
    }, 300)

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

const toggleOwnerSelectAll = (val) => {
  if (val) {
    selectedPendingIds.value = ownerPendingRequests.value.map(o => o.oid)
  } else {
    selectedPendingIds.value = []
  }
}

watch(ownerPendingRequests, (list) => {
  if (selectedPendingIds.value.length === list.length && list.length > 0) {
    ownerSelectAll.value = true
  } else {
    ownerSelectAll.value = false
  }
})

// 订单状态辅助函数
const getOrderStatusType = (status) => {
  const normalized = normalizeStatus(status)
  const types = {
    pending: 'warning',          // 橙色 - 待确认/待支付
    payment_required: 'warning', // 橙色 - 待支付
    confirmed: 'primary',       // 蓝色 - 已确认
    active: 'success',          // 绿色 - 进行中
    completed: 'info',          // 灰色 - 已完成
    cancelled: 'info',          // 灰色 - 已取消
    rejected: 'danger',          // 红色 - 已拒绝
    dispute: 'danger'           // 红色 - 进入仲裁
  }
  return types[normalized] || 'info'
}

const getOrderStatusText = (status) => {
  const normalized = normalizeStatus(status)
  const texts = {
    pending: '待确认',
    payment_required: '待支付',
    confirmed: '已确认',
    active: '进行中',
    completed: '已完成',
    cancelled: '已取消',
    rejected: '已拒绝',
    dispute: '进入仲裁'
  }
  return texts[normalized] || '未知状态'
}

// 其他订单操作函数
const goToItems = () => {
  router.push('/items')
}

const viewOrderDetail = (order) => {
  if (order && order.oid) {
    router.push(`/orders/${order.oid}`)
  }
}

// 支付动作仍保留由物品详情发起；我的租赁界面不再重复提示已支付订单

const startOrder = async (order) => {
  try {
    await ElMessageBox.confirm('确认开始租赁吗?', '提示', {
      confirmButtonText: '确认开始',
      cancelButtonText: '取消',
      type: 'warning'
    })

    const resp = await orderApi.startRental(order.oid)
    if (resp && resp.status === 'success') {
      order.status = 'in_progress'
      ElMessage.success('租赁已开始')
      await loadMyOrders()
    } else {
      ElMessage.error('开始租赁失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('开始租赁失败:', error)
      ElMessage.error('开始租赁失败，请重试')
    }
  }
}

const completeOrder = async (order) => {
  try {
    await ElMessageBox.confirm('确认已归还物品并完成订单吗?', '提示', {
      confirmButtonText: '确认完成',
      cancelButtonText: '取消',
      type: 'success'
    })

    const resp = await orderApi.completeReturn(order.oid)
    order.status = 'completed'
    const isRenter = userStore.userInfo?.uid === order.renter_uid
    const renterCoin = resp?.balances?.renter_coin
    const ownerCoin = resp?.balances?.owner_coin
    const newCoin = isRenter ? renterCoin : ownerCoin
    if (typeof newCoin === 'number') {
      userStore.updateUserCoin(newCoin)
    }    const newCreditScore = resp?.credit_score
    if (isRenter && typeof newCreditScore === 'number') {
      userStore.updateUserInfo({ credit_score: newCreditScore })
    }    ElMessage.success('订单已完成，押金已结算退回')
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
    // 先获取最新订单状态，确保订单已完成
    const orderResponse = await orderApi.getOrderById(order.oid)
    const latestOrder = orderResponse?.data
    console.log('获取的订单信息:', latestOrder)
    if (!latestOrder || latestOrder.status !== 'completed') {
      ElMessage.error('只能评价已完成的订单')
      console.log('订单状态:', latestOrder?.status)
      return
    }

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

    // 确定被评价方：根据当前用户身份
    const isRenter = userStore.userInfo.uid === order.renter_uid
    const reviewee_uid = isRenter ? order.owner_uid : order.renter_uid

    // 检查reviewee_uid是否有效
    if (!reviewee_uid) {
      ElMessage.error('无法确定被评价方，请刷新后重试')
      console.error('reviewee_uid为空，renter_uid:', order.renter_uid, 'owner_uid:', order.owner_uid)
      return
    }

    // Let user choose whether to submit anonymously
    let isAnonymous = false
    try {
      await ElMessageBox.confirm('是否以匿名身份提交该评价？', '匿名评价选择', {
        confirmButtonText: '匿名提交',
        cancelButtonText: '公开提交',
        type: 'info'
      })
      isAnonymous = true
    } catch (e) {
      // If user clicked "公开提交" or closed the dialog, treat as non-anonymous
      if (e !== 'cancel') throw e
      isAnonymous = false
    }

    const reviewData = {
      oid: order.oid,
      reviewer_uid: userStore.userInfo.uid,
      reviewee_uid: reviewee_uid,
      rating: rating,
      comment: comment,
      is_anonymous: !!isAnonymous
    }

    console.log('提交评价数据:', reviewData)
    const response = await reviewApi.createReview(reviewData)
    console.log('评价API响应:', response)
    if (response && response.status === 'success') {
      ElMessage.success('评价提交成功')
      order.reviewed = true
      // 刷新订单列表确保UI同步
      setTimeout(() => {
        loadOrders()
      }, 500)
    } else {
      console.error('评价失败，响应:', response)
      ElMessage.error('提交评价失败: ' + (response?.message || '未知错误'))
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Review submission error:', error)
      console.log('错误详情:', error.response?.data)
      console.log('错误状态码:', error.response?.status)
      console.log('完整错误对象:', {
        data: error.response?.data,
        status: error.response?.status,
        statusText: error.response?.statusText
      })
      const errorMsg = error.response?.data?.message || error.message || '未知错误'
      ElMessage.error('提交评价失败: ' + errorMsg)
    }
  }
}

const contactOwner = async (order) => {
  try {
    const response = await messageApi.sendMessage({
      sender_uid: userStore.userInfo.uid,
      receiver_uid: order.owner_uid,
      content: `您好，我对您的订单 ${order.oid} 中 ${order.item_title || order.item_name} 有些问题想咨询您。`
    })

    if (response && response.status === 'success') {
      ElMessage.success('发送消息成功')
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
    ElMessage.error('发送消息失败')
  }
}

const contactRenter = async (order) => {
  try {
    const response = await messageApi.sendMessage({
      sender_uid: userStore.userInfo.uid,
      receiver_uid: order.renter_uid,
      content: `您好，我是您的订单 ${order.oid} 中 ${order.item_title || order.item_name} 的物主。`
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
    ElMessage.error('发送消息失败')
  }
}

// 仲裁相关方法
const canApplyArbitration = (order) => {
  if (!order || !userStore.userInfo) return false

  // 只能对已完成订单申请仲裁，或者已处于dispute状态但没有仲裁记录
  if (order.status !== 'completed' && order.status !== 'dispute') return false

  // 必须是订单的参与者（租客或物主）
  const uid = userStore.userInfo.uid
  const isParticipant = order.renter_uid === uid || order.owner_uid === uid

  if (!isParticipant) return false

  // 如果订单状态是dispute，说明已有仲裁记录，不能再次申请
  if (order.status === 'dispute') return false

  return true
}

const handleApplyArbitration = (order) => {
  currentOrder.value = order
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

    const respondentUid = currentOrder.value.renter_uid === userStore.userInfo.uid
      ? currentOrder.value.owner_uid
      : currentOrder.value.renter_uid

    const arbitrationData = {
      oid: currentOrder.value.oid,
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
      await loadMyOrders()
    } else {
      ElMessage.error(response.message || '提交仲裁申请失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('提交仲裁申请失败:', error)
      ElMessage.error(error?.response?.data?.message || error?.message || '提交仲裁申请失败')
    }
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
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
}

.order-actions-left {
  display: flex;
  gap: 10px;
  align-items: center;
  flex-wrap: wrap;
}

.order-actions-right {
  display: flex;
  gap: 10px;
  align-items: center;
}

.order-footer {
  margin-top: 15px;
  padding-top: 15px;
  border-top: 1px solid #f0f0f0;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.create-time {
  font-size: 12px;
  color: #c0c4cc;
}

.order-actions {
  display: flex;
  gap: 10px;
  align-items: center;
  flex-wrap: wrap;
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
</style>
