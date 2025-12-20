<template>
  <div class="arbitration-management-page">
    <div class="page-header">
      <h1>仲裁管理</h1>
      <p>处理用户提交的仲裁申请</p>
    </div>

    <!-- 状态筛选 -->
    <el-card class="filter-card">
      <el-form :model="filters" inline>
        <el-form-item label="仲裁状态：">
          <el-select v-model="filters.status" placeholder="全部状态" clearable style="width: 140px;">
            <el-option label="待处理" value="pending" />
            <el-option label="已解决" value="resolved" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadArbitrations" style="width: 90px;">
            <el-icon><Search /></el-icon>
            查询
          </el-button>
          <el-button @click="resetFilters" style="width: 90px;">
            <el-icon><Refresh /></el-icon>
            重置
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 仲裁列表 -->
    <el-card class="arbitrations-list-card">
      <template #header>
        <div class="card-header">
          <span>仲裁列表</span>
          <el-tag v-if="arbitrations.length > 0" type="primary">
            共 {{ total }} 条记录
          </el-tag>
        </div>
      </template>

      <div v-loading="loading" class="arbitrations-content">
        <div v-if="arbitrations.length === 0" class="empty-state">
          <el-empty description="暂无仲裁记录" />
        </div>

        <div v-else>
          <div
            v-for="arbitration in arbitrations"
            :key="arbitration.aid"
            class="arbitration-item"
            :class="{ 'pending': arbitration.status === 'pending' }"
          >
            <!-- 仲裁基本信息 -->
            <div class="arbitration-basic">
              <div class="basic-left">
                <div class="arbitration-id">仲裁号: #{{ arbitration.aid }}</div>
                <div class="order-id">订单: #{{ arbitration.oid }}</div>
                <div class="applicant-info">
                  申请人: {{ arbitration.applicant_name }} (ID: {{ arbitration.applicant_uid }})
                </div>
              </div>
              <div class="basic-right">
                <el-tag :type="getStatusType(arbitration.status)" size="large">
                  {{ getStatusText(arbitration.status) }}
                </el-tag>
                <div class="time-info">
                  {{ formatDateTime(arbitration.created_at) }}
                </div>
              </div>
            </div>

            <!-- 操作按钮 -->
            <div class="arbitration-actions">
              <el-button
                v-if="arbitration.status === 'pending'"
                type="primary"
                @click="handleArbitrate(arbitration)"
              >
                开始处理
              </el-button>

              <el-button
                v-if="arbitration.status === 'pending' || arbitration.status === 'processing'"
                @click="viewOrderDetails(arbitration.oid)"
              >
                查看订单
              </el-button>

              <el-button
                @click="viewArbitrationDetails(arbitration)"
              >
                查看详情
              </el-button>
            </div>
          </div>

          <!-- 分页 -->
          <div style="margin-top: 20px; display: flex; justify-content: flex-end;">
            <el-pagination
              v-model:current-page="currentPage"
              v-model:page-size="pageSize"
              :page-sizes="[10, 20, 50, 100]"
              layout="total, sizes, prev, pager, next, jumper"
              :total="total"
              @size-change="handleSizeChange"
              @current-change="handleCurrentChange"
            />
          </div>
        </div>
      </div>
    </el-card>

    <!-- 仲裁处理对话框 -->
    <el-dialog
      v-model="arbitrationDialogVisible"
      title="处理仲裁"
      width="700px"
      :close-on-click-modal="false"
    >
      <el-form
        ref="arbitrationFormRef"
        :model="arbitrationForm"
        :rules="rules"
        label-width="140px"
      >
        <el-form-item label="处理结果" prop="decision">
          <el-input
            v-model="arbitrationForm.decision"
            type="textarea"
            :rows="4"
            placeholder="请详细说明仲裁处理结果..."
            maxlength="500"
            show-word-limit
          />
        </el-form-item>

        <el-form-item label="罚款设置">
          <el-switch
            v-model="arbitrationForm.hasPenalty"
            active-text="有罚款"
            inactive-text="无罚款"
          />
        </el-form-item>

        <template v-if="arbitrationForm.hasPenalty">
          <el-form-item label="罚款金额" prop="penalty_amount">
            <el-input-number
              v-model="arbitrationForm.penalty_amount"
              :min="0"
              :precision="2"
              placeholder="请输入罚款金额"
              style="width: 200px"
            />
            <span style="margin-left: 10px;">智享币</span>
          </el-form-item>

          <el-form-item label="被罚方">
            <div class="penalized-info">
              <span class="penalized-user">
                {{ currentArbitration?.respondent_name || `用户 ID: ${currentArbitration?.respondent_uid}` }}
              </span>
              <el-tag size="small" type="warning">默认被申请人</el-tag>
            </div>
          </el-form-item>
              </template>

        <!-- 信用分设置 -->
        <el-divider content-position="left">信用分调整</el-divider>

        <el-form-item label="申请方信用分变化">
          <div style="display: flex; align-items: center; gap: 10px; flex-wrap: wrap;">
            <el-input-number
              v-model="arbitrationForm.applicant_credit_change"
              :min="-50"
              :max="50"
              placeholder="正数为奖励，负数为惩罚"
              style="width: 240px"
            />
            <span style="color: #606266;">分</span>
            <span class="credit-hint" style="color: #909399; font-size: 12px; flex: 1; min-width: 200px;">
              {{ currentArbitration?.applicant_name || `用户 ID: ${currentArbitration?.applicant_uid}` }}
            </span>
          </div>
        </el-form-item>

        <el-form-item label="被申请方信用分变化">
          <div style="display: flex; align-items: center; gap: 10px; flex-wrap: wrap;">
            <el-input-number
              v-model="arbitrationForm.respondent_credit_change"
              :min="-50"
              :max="50"
              placeholder="正数为奖励，负数为惩罚"
              style="width: 240px"
            />
            <span style="color: #606266;">分</span>
            <span class="credit-hint" style="color: #909399; font-size: 12px; flex: 1; min-width: 200px;">
              {{ currentArbitration?.respondent_name || `用户 ID: ${currentArbitration?.respondent_uid}` }}
            </span>
          </div>
        </el-form-item>
      </el-form>

      <template #footer>
        <span class="dialog-footer">
          <el-button @click="arbitrationDialogVisible = false">取消</el-button>
          <el-button
            type="primary"
            :loading="submitting"
            @click="submitArbitration"
          >
            提交结果
          </el-button>
        </span>
      </template>
    </el-dialog>

    <!-- 仲裁详情对话框 -->
    <el-dialog
      v-model="detailDialogVisible"
      title="仲裁详情"
      width="800px"
      :close-on-click-modal="false"
    >
      <div v-if="currentArbitration" class="arbitration-detail">
        <!-- 基本信息 -->
        <div class="detail-section">
          <h4>基本信息</h4>
          <div class="detail-row">
            <span class="label">仲裁号:</span>
            <span class="value">#{{ currentArbitration.aid }}</span>
          </div>
          <div class="detail-row">
            <span class="label">订单号:</span>
            <span class="value">#{{ currentArbitration.oid }}</span>
          </div>
          <div class="detail-row">
            <span class="label">状态:</span>
            <el-tag :type="getStatusType(currentArbitration.status)">
              {{ getStatusText(currentArbitration.status) }}
            </el-tag>
          </div>
          <div class="detail-row">
            <span class="label">创建时间:</span>
            <span class="value">{{ formatDateTime(currentArbitration.created_at) }}</span>
          </div>
          <div class="detail-row" v-if="currentArbitration.resolved_at">
            <span class="label">解决时间:</span>
            <span class="value">{{ formatDateTime(currentArbitration.resolved_at) }}</span>
          </div>
        </div>

        <!-- 当事人信息 -->
        <div class="detail-section">
          <h4>当事人信息</h4>
          <div class="parties-detail">
            <div class="party-detail">
              <h5>物主</h5>
              <p>{{ currentArbitration.owner_name || currentArbitration.applicant_name }} (ID: {{ currentArbitration.owner_uid || currentArbitration.applicant_uid }})</p>
              <el-tag v-if="currentArbitration.applicant_uid === (currentArbitration.owner_uid || currentArbitration.applicant_uid)" size="small" type="primary">申请人</el-tag>
            </div>
            <div class="party-detail">
              <h5>租赁者</h5>
              <p>{{ currentArbitration.renter_name || currentArbitration.respondent_name }} (ID: {{ currentArbitration.renter_uid || currentArbitration.respondent_uid }})</p>
              <el-tag v-if="currentArbitration.applicant_uid === (currentArbitration.renter_uid || currentArbitration.respondent_uid)" size="small" type="primary">申请人</el-tag>
            </div>
          </div>
        </div>

        <!-- 订单财务信息 -->
        <div class="detail-section" v-if="currentArbitration.total_rent || currentArbitration.deposit">
          <h4>订单费用</h4>
          <div class="financial-details">
            <div class="financial-item">
              <span class="label">租金:</span>
              <span class="amount">{{ currentArbitration.total_rent || 0 }} 智享币</span>
            </div>
            <div class="financial-item" v-if="currentArbitration.deposit">
              <span class="label">押金:</span>
              <span class="amount">{{ currentArbitration.deposit }} 智享币</span>
            </div>
            <div class="financial-item total" v-if="currentArbitration.total_rent && currentArbitration.deposit">
              <span class="label">总计:</span>
              <span class="amount">{{ parseFloat(currentArbitration.total_rent || 0) + parseFloat(currentArbitration.deposit || 0) }} 智享币</span>
            </div>
          </div>
        </div>

        <!-- 争议原因 -->
        <div class="detail-section">
          <h4>争议原因</h4>
          <div class="dispute-content">
            {{ currentArbitration.dispute_reason }}
          </div>
        </div>

        <!-- 证据材料 -->
        <div class="detail-section" v-if="parseEvidenceUrls(currentArbitration.evidence_urls).length > 0">
          <h4>证据材料</h4>
          <div class="evidence-list">
            <div
              v-for="(url, index) in parseEvidenceUrls(currentArbitration.evidence_urls)"
              :key="index"
              class="evidence-item"
            >
              <el-link :href="url" target="_blank" type="primary">
                查看证据 {{ index + 1 }}
              </el-link>
            </div>
          </div>
        </div>

        <!-- 处理结果 -->
        <div class="detail-section" v-if="currentArbitration.status === 'resolved'">
          <h4>处理结果</h4>
          <div class="resolution-content">
            <p>{{ currentArbitration.decision }}</p>
            <div v-if="currentArbitration.penalty_amount > 0" class="penalty">
              <div class="penalty-amount">
                罚款: {{ currentArbitration.penalty_amount }} 智享币
              </div>
              <div class="penalty-user">
                被罚方: {{ getPenalizedUserInfo() }}
              </div>
            </div>

            <!-- 信用分变动 -->
            <div v-if="currentArbitration.credit_changes" class="credit-changes">
              <div class="credit-change-item" v-if="currentArbitration.credit_changes.applicant">
                <span class="user-label">申请方信用分:</span>
                <span class="credit-change" :class="getCreditChangeClass(currentArbitration.credit_changes.applicant.amount)">
                  {{ currentArbitration.credit_changes.applicant.amount > 0 ? '+' : '' }}{{ currentArbitration.credit_changes.applicant.amount }} 分
                </span>
                <span class="score-info">
                  ({{ currentArbitration.credit_changes.applicant.before_score }} → {{ currentArbitration.credit_changes.applicant.after_score }})
                </span>
              </div>
              <div class="credit-change-item" v-if="currentArbitration.credit_changes.respondent">
                <span class="user-label">被申请方信用分:</span>
                <span class="credit-change" :class="getCreditChangeClass(currentArbitration.credit_changes.respondent.amount)">
                  {{ currentArbitration.credit_changes.respondent.amount > 0 ? '+' : '' }}{{ currentArbitration.credit_changes.respondent.amount }} 分
                </span>
                <span class="score-info">
                  ({{ currentArbitration.credit_changes.respondent.before_score }} → {{ currentArbitration.credit_changes.respondent.after_score }})
                </span>
              </div>
              <!-- 调试信息 -->
              <div v-if="!currentArbitration.credit_changes.applicant && !currentArbitration.credit_changes.respondent" style="color: #999; font-size: 12px; margin-top: 8px;">
                暂无信用分变动记录
              </div>
            </div>
          </div>
        </div>
      </div>

      <template #footer>
        <span class="dialog-footer">
          <el-button @click="detailDialogVisible = false">关闭</el-button>
          <el-button
            v-if="currentArbitration && currentArbitration.status === 'pending'"
            type="primary"
            @click="handleArbitrate(currentArbitration)"
          >
            开始处理
          </el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Refresh } from '@element-plus/icons-vue'
import { arbitrationApi } from '@/api'
import { useRouter } from 'vue-router'

const router = useRouter()

// 响应式数据
const loading = ref(false)
const submitting = ref(false)
const arbitrationDialogVisible = ref(false)
const detailDialogVisible = ref(false)
const arbitrations = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)
const currentArbitration = ref(null)

// 筛选条件
const filters = reactive({
  status: ''
})

// 仲裁处理表单
const arbitrationForm = reactive({
  decision: '',
  hasPenalty: false,
  penalty_amount: 0,
  penalized_user_uid: null,
  applicant_credit_change: 0,
  respondent_credit_change: 0
})

// 表单验证规则
const rules = {
  decision: [
    { required: true, message: '请输入处理结果', trigger: 'blur' }
  ],
  penalty_amount: [
    {
      validator: (rule, value, callback) => {
        if (arbitrationForm.hasPenalty && (!value || value <= 0)) {
          callback(new Error('罚款金额必须大于0'))
        } else {
          callback()
        }
      },
      trigger: 'blur'
    }
  ]
}

// 方法
const getStatusType = (status) => {
  const types = {
    pending: 'warning',
    resolved: 'success'
  }
  return types[status] || 'info'
}

const getStatusText = (status) => {
  const texts = {
    pending: '待处理',
    resolved: '已解决'
  }
  return texts[status] || status
}

const formatDateTime = (dateString) => {
  if (!dateString) return ''
  return new Date(dateString).toLocaleString('zh-CN')
}

// 解析证据URLs
const parseEvidenceUrls = (evidenceUrls) => {
  if (!evidenceUrls) return []

  // 如果是字符串，尝试解析为数组
  if (typeof evidenceUrls === 'string') {
    try {
      const parsed = JSON.parse(evidenceUrls)
      return Array.isArray(parsed) ? parsed : []
    } catch (e) {
      console.error('解析证据URL失败:', e)
      return []
    }
  }

  // 如果已经是数组，直接返回
  if (Array.isArray(evidenceUrls)) {
    return evidenceUrls
  }

  // 其他情况返回空数组
  return []
}

const loadArbitrations = async () => {
  try {
    loading.value = true
    const params = {
      admin_uid: 1, // 假设当前管理员ID为1，实际应该从用户信息获取
      limit: pageSize.value,
      offset: (currentPage.value - 1) * pageSize.value,
      ...(filters.status && { status: filters.status })
    }

    const response = await arbitrationApi.getArbitrations(params)

    if (response.status === 'success') {
      arbitrations.value = response.data || []
      total.value = response.total || 0
    } else {
      ElMessage.error('获取仲裁列表失败')
    }
  } catch (error) {
    console.error('获取仲裁列表失败:', error)
    ElMessage.error('获取仲裁列表失败')
  } finally {
    loading.value = false
  }
}

const handleSizeChange = (val) => {
  pageSize.value = val
  loadArbitrations()
}

const handleCurrentChange = (val) => {
  currentPage.value = val
  loadArbitrations()
}

const resetFilters = () => {
  filters.status = ''
  currentPage.value = 1
  loadArbitrations()
}

const handleArbitrate = (arbitration) => {
  currentArbitration.value = arbitration
  arbitrationForm.decision = ''
  arbitrationForm.hasPenalty = false
  arbitrationForm.penalty_amount = 0
  // 默认被罚方为被申请人（respondent_uid）
  arbitrationForm.penalized_user_uid = arbitration.respondent_uid
  // 重置信用分变化
  arbitrationForm.applicant_credit_change = 0
  arbitrationForm.respondent_credit_change = 0
  arbitrationDialogVisible.value = true
}

const submitArbitration = async () => {
  try {
    await ElMessageBox.confirm('确定要提交仲裁处理结果吗？', '确认提交', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })

    submitting.value = true

    const data = {
      decision: arbitrationForm.decision,
      ...(arbitrationForm.hasPenalty && {
        penalty_amount: arbitrationForm.penalty_amount,
        penalized_user_uid: arbitrationForm.penalized_user_uid
      }),
      // 添加信用分变化
      applicant_credit_change: arbitrationForm.applicant_credit_change,
      respondent_credit_change: arbitrationForm.respondent_credit_change
    }

    const response = await arbitrationApi.resolveArbitration(currentArbitration.value.aid, data)

    if (response.status === 'success') {
      ElMessage.success('仲裁处理结果已提交')
      arbitrationDialogVisible.value = false
      loadArbitrations() // 刷新列表
    } else {
      ElMessage.error(response.message || '提交仲裁结果失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('提交仲裁结果失败:', error)
      ElMessage.error('提交仲裁结果失败')
    }
  } finally {
    submitting.value = false
  }
}

const viewOrderDetails = (oid) => {
  router.push(`/orders/${oid}`)
}

const viewArbitrationDetails = async (arbitration) => {
  try {
    // 调用API获取完整的仲裁详情（包括信用分变动）
    const response = await arbitrationApi.getArbitrationById(arbitration.aid)

    if (response.status === 'success') {
      currentArbitration.value = response.data
      detailDialogVisible.value = true
    } else {
      ElMessage.error(response.message || '获取仲裁详情失败')
    }
  } catch (error) {
    console.error('获取仲裁详情失败:', error)
    ElMessage.error('获取仲裁详情失败')
  }
}

const getPenalizedUserInfo = () => {
  if (!currentArbitration.value) return ''

  // 默认显示为被申请人（respondent_uid）
  const respondentName = currentArbitration.value.respondent_name
  const respondentId = currentArbitration.value.respondent_uid

  return respondentName ? `${respondentName} (ID: ${respondentId})` : `用户 ID: ${respondentId}`
}

// 获取信用分变化的样式类
const getCreditChangeClass = (amount) => {
  if (amount > 0) return 'credit-positive'
  if (amount < 0) return 'credit-negative'
  return 'credit-neutral'
}

// 页面加载时获取数据
onMounted(() => {
  loadArbitrations()
})
</script>

<style scoped>
.arbitration-management-page {
  padding: 24px;
  max-width: 1200px;
  margin: 0 auto;
}

.page-header {
  margin-bottom: 24px;
}

.page-header h1 {
  margin: 0 0 8px 0;
  font-size: 24px;
  color: #303133;
}

.page-header p {
  margin: 0;
  color: #909399;
  font-size: 14px;
}

.filter-card {
  margin-bottom: 24px;
}

.filter-card :deep(.el-form-item) {
  margin-bottom: 0;
}

.filter-card :deep(.el-form-item__label) {
  font-weight: 500;
  color: #303133;
}

.arbitrations-list-card {
  margin-bottom: 24px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.arbitrations-content {
  min-height: 400px;
}

.empty-state {
  padding: 40px 0;
}

.arbitration-item {
  border: 1px solid #ebeef5;
  border-radius: 8px;
  padding: 16px;
  margin-bottom: 12px;
  transition: all 0.3s;
  background: white;
}

.arbitration-item:hover {
  box-shadow: 0 2px 12px rgba(0,0,0,0.1);
}

.arbitration-item.pending {
  border-left: 4px solid #e6a23c;
}

.arbitration-basic {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 12px;
}

.basic-left {
  flex: 1;
}

.basic-right {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 8px;
}

.arbitration-id {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 4px;
}

.order-id {
  font-size: 14px;
  color: #606266;
  margin-bottom: 4px;
}

.applicant-info {
  font-size: 14px;
  color: #606266;
}

.time-info {
  font-size: 12px;
  color: #909399;
}

.arbitration-details {
  margin-bottom: 16px;
}

.parties {
  display: flex;
  gap: 32px;
  margin-bottom: 12px;
}

.party {
  display: flex;
  align-items: center;
  gap: 8px;
}

.party label {
  font-weight: 500;
  color: #606266;
  min-width: 80px;
}

.financial-info {
  margin-bottom: 12px;
}

.financial-info label {
  font-weight: 500;
  color: #606266;
  display: block;
  margin-bottom: 8px;
}

.financial-details {
  display: flex;
  flex-wrap: wrap;
  gap: 20px;
  padding: 12px 16px;
  background: #f0f9ff;
  border-radius: 6px;
  border-left: 3px solid #409eff;
}

.financial-item {
  display: flex;
  align-items: center;
  gap: 8px;
}

.financial-item .label {
  font-weight: 500;
  color: #606266;
  margin-bottom: 0;
}

.financial-item .amount {
  font-weight: 600;
  color: #303133;
  font-size: 15px;
}

.financial-item.total {
  border-left: 2px solid #e6a23c;
  padding-left: 10px;
  margin-left: 5px;
}

.financial-item.total .amount {
  color: #e6a23c;
  font-size: 16px;
}

.dispute-info {
  margin-bottom: 12px;
}

.dispute-info label {
  font-weight: 500;
  color: #606266;
  display: block;
  margin-bottom: 8px;
}

.dispute-info p {
  margin: 0;
  padding: 8px 12px;
  background: #f8f9fa;
  border-radius: 4px;
  color: #606266;
  line-height: 1.5;
}

.evidence {
  margin-bottom: 12px;
}

.evidence label {
  font-weight: 500;
  color: #606266;
  display: block;
  margin-bottom: 8px;
}

.evidence-list {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.evidence-item {
  padding: 4px 0;
}

.time-info {
  display: flex;
  gap: 24px;
  font-size: 12px;
  color: #909399;
  margin-bottom: 16px;
}

.resolution {
  border-top: 1px solid #ebeef5;
  padding-top: 16px;
}

.resolution label {
  font-weight: 500;
  color: #606266;
  display: block;
  margin-bottom: 8px;
}

.resolution-content p {
  margin: 0 0 12px 0;
  padding: 8px 12px;
  background: #f0f9ff;
  border-radius: 4px;
  color: #606266;
  line-height: 1.5;
}

.penalty {
  display: flex;
  gap: 16px;
  font-size: 14px;
}

.penalty-amount {
  color: #e6a23c;
  font-weight: 600;
}

.penalty-user {
  color: #f56c6c;
}

/* 仲裁处理对话框中的被罚方信息 */
.penalized-info {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 8px 12px;
  background: #fef0f0;
  border: 1px solid #fcd3d3;
  border-radius: 6px;
}

.penalized-user {
  font-weight: 500;
  color: #303133;
}

.arbitration-actions {
  display: flex;
  gap: 8px;
  justify-content: flex-end;
}

/* 仲裁详情对话框样式 */
.arbitration-detail {
  max-height: 60vh;
  overflow-y: auto;
}

.detail-section {
  margin-bottom: 24px;
  padding-bottom: 16px;
  border-bottom: 1px solid #ebeef5;
}

.detail-section:last-child {
  border-bottom: none;
  margin-bottom: 0;
}

.detail-section h4 {
  margin: 0 0 12px 0;
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.detail-row {
  display: flex;
  align-items: center;
  margin-bottom: 8px;
}

.detail-row .label {
  width: 80px;
  font-weight: 500;
  color: #606266;
}

.detail-row .value {
  flex: 1;
  color: #303133;
}

.parties-detail {
  display: flex;
  gap: 32px;
}

.party-detail {
  flex: 1;
}

.party-detail h5 {
  margin: 0 0 8px 0;
  font-size: 14px;
  font-weight: 600;
  color: #303133;
}

.party-detail p {
  margin: 0 0 8px 0;
  color: #606266;
}

.dispute-content {
  padding: 12px 16px;
  background: #f8f9fa;
  border-radius: 6px;
  color: #606266;
  line-height: 1.6;
}

.evidence-list {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.evidence-item {
  padding: 4px 0;
}

.resolution-content p {
  padding: 12px 16px;
  background: #f0f9ff;
  border-radius: 6px;
  color: #606266;
  line-height: 1.6;
  margin: 0 0 12px 0;
}

.penalty {
  display: flex;
  gap: 16px;
  font-size: 14px;
}

.penalty-amount {
  color: #e6a23c;
  font-weight: 600;
}

.penalty-user {
  color: #f56c6c;
}

/* 信用分变动样式 */
.credit-changes {
  margin-top: 12px;
  padding: 12px;
  background: #f9f9f9;
  border-radius: 4px;
  border-left: 4px solid #409eff;
}

.credit-change-item {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
  font-size: 14px;
}

.credit-change-item:last-child {
  margin-bottom: 0;
}

.user-label {
  color: #606266;
  font-weight: 500;
  min-width: 100px;
}

.credit-change {
  font-weight: 600;
  font-size: 15px;
}

.credit-positive {
  color: #67c23a;
}

.credit-negative {
  color: #f56c6c;
}

.credit-neutral {
  color: #909399;
}

.score-info {
  color: #909399;
  font-size: 12px;
}

@media (max-width: 768px) {
  .arbitration-management-page {
    padding: 16px;
  }

  .arbitration-basic {
    flex-direction: column;
    gap: 12px;
  }

  .basic-right {
    align-items: flex-start;
  }

  .arbitration-actions {
    flex-wrap: wrap;
    gap: 8px;
  }

  .parties-detail {
    flex-direction: column;
    gap: 16px;
  }

  .penalty {
    flex-direction: column;
    gap: 8px;
  }

  .financial-details {
    flex-direction: column;
    gap: 10px;
  }

  .financial-item.total {
    border-left: none;
    padding-left: 0;
    margin-left: 0;
    border-top: 1px solid #e6a23c;
    padding-top: 8px;
    margin-top: 5px;
  }
}
</style>