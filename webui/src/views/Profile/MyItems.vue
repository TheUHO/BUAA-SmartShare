<template>
  <div class="my-items-page">
    <div class="page-header">
      <div class="header-content">
        <h1>我的物品</h1>
        <el-button type="primary" @click="goToPublish">
          <el-icon><Plus /></el-icon>
          发布物品
        </el-button>
      </div>
    </div>

    <!-- 统计卡片 -->
    <div class="stats-cards">
      <el-row :gutter="20">
        <el-col :span="6">
          <el-card class="stat-card">
            <div class="stat-content">
              <div class="stat-icon published">
                <el-icon><Box /></el-icon>
              </div>
              <div class="stat-info">
                <div class="stat-number">{{ stats.total }}</div>
                <div class="stat-label">全部物品</div>
              </div>
            </div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card class="stat-card">
            <div class="stat-content">
              <div class="stat-icon available">
                <el-icon><Check /></el-icon>
              </div>
              <div class="stat-info">
                <div class="stat-number">{{ stats.available }}</div>
                <div class="stat-label">可租物品</div>
              </div>
            </div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card class="stat-card">
            <div class="stat-content">
              <div class="stat-icon rented">
                <el-icon><Clock /></el-icon>
              </div>
              <div class="stat-info">
                <div class="stat-number">{{ stats.rented }}</div>
                <div class="stat-label">已出租</div>
              </div>
            </div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card class="stat-card">
            <div class="stat-content">
              <div class="stat-icon earnings">
                <el-icon><Coin /></el-icon>
              </div>
              <div class="stat-info">
                <div class="stat-number">￥{{ stats.totalEarnings }}</div>
                <div class="stat-label">总收益</div>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </div>

    <!-- 筛选和搜索 -->
    <el-card class="filter-card">
      <el-row :gutter="20" align="middle">
        <el-col :span="6">
          <el-select v-model="filterStatus" placeholder="全部状态" @change="loadItems">
            <el-option label="全部状态" value="" />
            <el-option label="可租" value="available" />
            <el-option label="已出租" value="rented" />
            <el-option label="暂停" value="paused" />
          </el-select>
        </el-col>
        <el-col :span="6">
          <el-select v-model="filterCategory" placeholder="全部分类" @change="loadItems">
            <el-option label="全部分类" value="" />
            <el-option
              v-for="category in categories"
              :key="category.value"
              :label="category.label"
              :value="category.value"
            />
          </el-select>
        </el-col>
        <el-col :span="8">
          <el-input
            v-model="searchKeyword"
            placeholder="搜索物品名称..."
            @input="onSearch"
            clearable
          >
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
          </el-input>
        </el-col>
        <el-col :span="4">
          <el-button @click="loadItems">刷新</el-button>
        </el-col>
      </el-row>
    </el-card>

    <!-- 物品列表 -->
    <el-card class="items-card">
      <div v-loading="loading" class="items-container">
        <div v-if="items.length === 0" class="empty-state">
          <el-empty description="暂无物品">
            <el-button type="primary" @click="goToPublish">发布第一个物品</el-button>
          </el-empty>
        </div>
        
        <div v-else class="items-grid">
          <div v-for="item in items" :key="item.iid" class="item-card">
            <el-card class="item-content" shadow="hover">
              <!-- 物品图片 -->
              <div class="item-image">
                <img
                  :src="getImageUrl(item.image_urls)"
                  :alt="item.title"
                  @error="onImageError"
                />
                <div class="status-badge" :class="item.status">
                  {{ getStatusText(item.status) }}
                </div>
              </div>

              <!-- 物品信息 -->
              <div class="item-info">
                <h3 class="item-title" @click="viewItem(item.iid)">{{ item.title }}</h3>
                <p class="item-description">{{ item.description }}</p>
                
                <div class="item-details">
                  <div class="price-info">
                    <span class="price">￥{{ item.daily_rent }}/天</span>
                    <span class="deposit">押金: ￥{{ item.deposit }}</span>
                  </div>
                  
                  <div class="stats-info">
                    <span class="stat-item">
                      <el-icon><View /></el-icon>
                      {{ item.view_count }}
                    </span>
                    <span class="stat-item">
                      <el-icon><Clock /></el-icon>
                      {{ item.rent_count }}次租赁
                    </span>
                  </div>
                </div>

                <div class="item-meta">
                  <span class="category">{{ item.category_name }}</span>
                  <span class="location">{{ item.campus }} - {{ item.location }}</span>
                  <span class="create-time">{{ formatDate(item.created_at) }}</span>
                </div>
              </div>

              <!-- 操作按钮 -->
              <div class="item-actions">
                <el-button size="small" @click="viewItem(item.iid)">
                  <el-icon><View /></el-icon>
                  查看详情
                </el-button>
                <el-button size="small" @click="editItem(item.iid)">
                  <el-icon><Edit /></el-icon>
                  编辑
                </el-button>
                <el-button 
                  size="small" 
                  :type="item.status === 'available' ? 'warning' : 'success'"
                  @click="toggleStatus(item)"
                >
                  <el-icon><Switch /></el-icon>
                  {{ item.status === 'available' ? '暂停租赁' : '恢复租赁' }}
                </el-button>
                <el-button 
                  size="small" 
                  type="danger" 
                  @click="deleteItem(item)"
                >
                  <el-icon><Delete /></el-icon>
                  删除
                </el-button>
              </div>
            </el-card>
          </div>
        </div>
      </div>

      <!-- 分页 -->
      <div v-if="items.length > 0" class="pagination">
        <el-pagination
          :current-page="currentPage"
          :page-size="pageSize"
          :total="total"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next, jumper"
          @current-change="handleCurrentChange"
          @size-change="handleSizeChange"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { 
  Plus, Box, Check, Clock, Coin, Search, View, Edit, Switch, Delete 
} from '@element-plus/icons-vue'
import { itemApi } from '@/api'
import { useUserStore } from '@/store/user'

const router = useRouter()
const userStore = useUserStore()

// 响应式数据
const loading = ref(false)
const items = ref([])
const stats = reactive({
  total: 0,
  available: 0,
  rented: 0,
  totalEarnings: 0
})

// 筛选和搜索
const filterStatus = ref('')
const filterCategory = ref('')
const searchKeyword = ref('')

// 分页
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)

// 分类数据
const categories = ref([
  { value: 1, label: '数码产品' },
  { value: 2, label: '生活电器' },
  { value: 3, label: '运动器材' },
  { value: 4, label: '学习用品' },
  { value: 5, label: '交通工具' },
  { value: 6, label: '其他' }
])

// 计算属性
const searchDebounceTimer = ref(null)

// 方法
const loadItems = async () => {
  if (!userStore.userInfo?.uid) {
    ElMessage.error('请先登录')
    router.push('/login')
    return
  }

  loading.value = true
  try {
    const params = {
      owner_uid: userStore.userInfo.uid,
      limit: pageSize.value,
      offset: (currentPage.value - 1) * pageSize.value
    }

    if (filterStatus.value) {
      params.status = filterStatus.value
    }
    if (filterCategory.value) {
      params.cid = filterCategory.value
    }
    if (searchKeyword.value) {
      params.search = searchKeyword.value
    }

    const response = await itemApi.getItems(params)
    items.value = response.data.data || []
    total.value = response.data.total || 0
    
    // 更新统计数据
    updateStats()
    
  } catch (error) {
    console.error('加载物品失败:', error)
    ElMessage.error('加载物品失败')
    items.value = []
  } finally {
    loading.value = false
  }
}

const updateStats = () => {
  stats.total = items.value.length
  stats.available = items.value.filter(item => item.status === 'available').length
  stats.rented = items.value.filter(item => item.status === 'rented').length
  stats.totalEarnings = items.value.reduce((total, item) => {
    return total + (item.rent_count * parseFloat(item.daily_rent))
  }, 0).toFixed(2)
}

const onSearch = () => {
  if (searchDebounceTimer.value) {
    clearTimeout(searchDebounceTimer.value)
  }
  searchDebounceTimer.value = setTimeout(() => {
    currentPage.value = 1
    loadItems()
  }, 500)
}

const handleCurrentChange = (page) => {
  currentPage.value = page
  loadItems()
}

const handleSizeChange = (size) => {
  pageSize.value = size
  currentPage.value = 1
  loadItems()
}

const goToPublish = () => {
  router.push('/publish')
}

const viewItem = (iid) => {
  router.push(`/items/${iid}`)
}

const editItem = (iid) => {
  router.push(`/publish?edit=${iid}`)
}

const toggleStatus = async (item) => {
  try {
    const newStatus = item.status === 'available' ? 'paused' : 'available'
    await itemApi.updateItem(item.iid, { status: newStatus })
    
    item.status = newStatus
    ElMessage.success(`物品状态已更新为: ${getStatusText(newStatus)}`)
    updateStats()
  } catch (error) {
    console.error('更新状态失败:', error)
    ElMessage.error('更新状态失败')
  }
}

const deleteItem = async (item) => {
  try {
    await ElMessageBox.confirm(
      `确认删除物品 "${item.title}" 吗？此操作无法撤销。`,
      '确认删除',
      {
        confirmButtonText: '确认删除',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    await itemApi.deleteItem(item.iid)
    ElMessage.success('物品删除成功')
    loadItems()
  } catch (error) {
    if (error === 'cancel') {
      return
    }
    console.error('删除物品失败:', error)
    ElMessage.error('删除物品失败')
  }
}

const getImageUrl = (imageUrls) => {
  if (Array.isArray(imageUrls) && imageUrls.length > 0) {
    return imageUrls[0]
  }
  return '/placeholder-image.jpg'
}

const onImageError = (event) => {
  event.target.src = '/placeholder-image.jpg'
}

const getStatusText = (status) => {
  const statusMap = {
    available: '可租',
    rented: '已出租',
    paused: '暂停'
  }
  return statusMap[status] || status
}

const formatDate = (dateString) => {
  return new Date(dateString).toLocaleDateString('zh-CN')
}

// 生命周期
onMounted(() => {
  loadItems()
})
</script>

<style scoped>
.my-items-page {
  padding: 20px;
  max-width: 1200px;
  margin: 0 auto;
}

.page-header {
  margin-bottom: 20px;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-content h1 {
  font-size: 24px;
  color: #303133;
  margin: 0;
}

.stats-cards {
  margin-bottom: 20px;
}

.stat-card {
  text-align: center;
}

.stat-content {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
}

.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  color: white;
}

.stat-icon.published {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.stat-icon.available {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
}

.stat-icon.rented {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
}

.stat-icon.earnings {
  background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
}

.stat-info {
  text-align: left;
}

.stat-number {
  font-size: 24px;
  font-weight: bold;
  color: #303133;
  line-height: 1;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin-top: 4px;
}

.filter-card {
  margin-bottom: 20px;
}

.items-card {
  min-height: 400px;
}

.empty-state {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 300px;
}

.items-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 20px;
}

.item-card {
  height: 100%;
}

.item-content {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.item-image {
  position: relative;
  height: 200px;
  overflow: hidden;
  border-radius: 8px 8px 0 0;
}

.item-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.status-badge {
  position: absolute;
  top: 8px;
  right: 8px;
  padding: 4px 8px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: bold;
  color: white;
}

.status-badge.available {
  background-color: #67c23a;
}

.status-badge.rented {
  background-color: #e6a23c;
}

.status-badge.paused {
  background-color: #909399;
}

.item-info {
  flex: 1;
  padding: 16px;
}

.item-title {
  font-size: 16px;
  font-weight: bold;
  color: #303133;
  margin: 0 0 8px 0;
  cursor: pointer;
  transition: color 0.3s;
}

.item-title:hover {
  color: #409eff;
}

.item-description {
  font-size: 14px;
  color: #606266;
  margin: 0 0 12px 0;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.item-details {
  margin-bottom: 12px;
}

.price-info {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 8px;
}

.price {
  font-size: 18px;
  font-weight: bold;
  color: #e6a23c;
}

.deposit {
  font-size: 12px;
  color: #909399;
}

.stats-info {
  display: flex;
  gap: 16px;
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  color: #909399;
}

.item-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 12px;
  color: #909399;
  margin-bottom: 12px;
}

.category {
  background-color: #f0f9ff;
  color: #1d4ed8;
  padding: 2px 6px;
  border-radius: 4px;
}

.item-actions {
  padding: 0 16px 16px;
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.pagination {
  display: flex;
  justify-content: center;
  margin-top: 20px;
}

@media (max-width: 768px) {
  .my-items-page {
    padding: 12px;
  }
  
  .items-grid {
    grid-template-columns: 1fr;
  }
  
  .stats-cards .el-col {
    margin-bottom: 12px;
  }
  
  .item-actions {
    flex-direction: column;
  }
}
</style>