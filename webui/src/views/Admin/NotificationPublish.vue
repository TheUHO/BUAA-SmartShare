<template>
  <div class="admin-notification-page">
    <div class="page-header">
      <h1>发布系统通知</h1>
      <p>向所有用户发布系统通知公告</p>
    </div>

    <el-card class="notification-form-card">
      <el-form
        ref="notificationFormRef"
        :model="notificationForm"
        :rules="rules"
        label-width="100px"
        @submit.prevent="handleSubmit"
      >
        <el-form-item label="通知标题" prop="title">
          <el-input
            v-model="notificationForm.title"
            placeholder="请输入通知标题"
            maxlength="100"
            show-word-limit
          />
        </el-form-item>

        <el-form-item label="通知内容" prop="content">
          <el-input
            v-model="notificationForm.content"
            type="textarea"
            :rows="6"
            placeholder="请输入通知内容"
            maxlength="1000"
            show-word-limit
          />
        </el-form-item>

        <el-form-item label="通知类型" prop="type">
          <el-select v-model="notificationForm.type" placeholder="选择通知类型">
            <el-option label="系统公告" value="system" />
            <el-option label="活动通知" value="activity" />
            <el-option label="维护通知" value="maintenance" />
            <el-option label="安全提醒" value="security" />
          </el-select>
        </el-form-item>

        <el-form-item label="优先级" prop="priority">
          <el-radio-group v-model="notificationForm.priority">
            <el-radio label="low">低</el-radio>
            <el-radio label="normal">普通</el-radio>
            <el-radio label="high">高</el-radio>
          </el-radio-group>
        </el-form-item>

        <el-form-item>
          <el-button
            type="primary"
            @click="handleSubmit"
            :loading="submitting"
            :disabled="!canSubmit"
          >
            发布通知
          </el-button>
          <el-button @click="handleReset">重置</el-button>
          <el-button @click="$router.push('/home')">取消</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 通知历史 -->
    <el-card class="history-card" v-if="notificationHistory.length > 0">
      <template #header>
        <div class="history-header">
          <h3>发布历史</h3>
          <el-button type="text" @click="refreshHistory">
            <el-icon><Refresh /></el-icon>
            刷新
          </el-button>
        </div>
      </template>

      <el-table :data="notificationHistory" stripe>
        <el-table-column prop="title" label="标题" min-width="200" />
        <el-table-column prop="type" label="类型" width="120">
          <template #default="{ row }">
            <el-tag :type="getTypeTagType(row.type)">
              {{ getTypeText(row.type) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="priority" label="优先级" width="100">
          <template #default="{ row }">
            <el-tag :type="getPriorityTagType(row.priority)" size="small">
              {{ getPriorityText(row.priority) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="发布时间" width="180">
          <template #default="{ row }">
            {{ formatDateTime(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120">
          <template #default="{ row }">
            <el-button
              type="text"
              size="small"
              @click="viewNotification(row)"
            >
              查看
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 通知详情对话框 -->
    <el-dialog
      v-model="detailDialogVisible"
      title="通知详情"
      width="600px"
    >
      <div v-if="selectedNotification">
        <h3>{{ selectedNotification.title }}</h3>
        <div class="notification-meta">
          <el-tag :type="getTypeTagType(selectedNotification.type)">
            {{ getTypeText(selectedNotification.type) }}
          </el-tag>
          <el-tag :type="getPriorityTagType(selectedNotification.priority)" class="ml-2">
            {{ getPriorityText(selectedNotification.priority) }}
          </el-tag>
          <span class="ml-3 text-gray-500">
            {{ formatDateTime(selectedNotification.created_at) }}
          </span>
        </div>
        <div class="notification-content mt-4">
          <p>{{ selectedNotification.content }}</p>
        </div>
        <div class="notification-stats mt-4">
          <p>已发送给 <strong>{{ selectedNotification.recipient_count || 0 }}</strong> 位用户</p>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Refresh } from '@element-plus/icons-vue'
import { useUserStore } from '@/store/user'
import { messageApi } from '@/api/message'

const userStore = useUserStore()

// 表单数据
const notificationForm = reactive({
  title: '',
  content: '',
  type: 'system',
  priority: 'normal'
})

// 表单验证规则
const rules = {
  title: [
    { required: true, message: '请输入通知标题', trigger: 'blur' },
    { min: 2, max: 100, message: '标题长度应在 2 到 100 个字符之间', trigger: 'blur' }
  ],
  content: [
    { required: true, message: '请输入通知内容', trigger: 'blur' },
    { min: 5, max: 1000, message: '内容长度应在 5 到 1000 个字符之间', trigger: 'blur' }
  ],
  type: [
    { required: true, message: '请选择通知类型', trigger: 'change' }
  ],
  priority: [
    { required: true, message: '请选择优先级', trigger: 'change' }
  ]
}

// 响应式数据
const notificationFormRef = ref(null)
const submitting = ref(false)
const notificationHistory = ref([])
const detailDialogVisible = ref(false)
const selectedNotification = ref(null)

// 计算属性
const canSubmit = computed(() => {
  return notificationForm.title.trim() &&
         notificationForm.content.trim() &&
         notificationForm.type &&
         notificationForm.priority &&
         !submitting.value
})

// 方法
const handleSubmit = async () => {
  if (!notificationFormRef.value) return

  try {
    await notificationFormRef.value.validate()

    await ElMessageBox.confirm(
      '确定要发布这条通知吗？发布后将发送给所有用户。',
      '确认发布',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    submitting.value = true

    // 这里调用API发送通知
    const response = await messageApi.sendSystemNotification({
      title: notificationForm.title,
      content: notificationForm.content,
      type: notificationForm.type,
      priority: notificationForm.priority,
      sender_uid: userStore.userInfo.uid
    })

    if (response.status === 'success') {
      ElMessage.success('通知发布成功！')
      handleReset()
      refreshHistory()
    } else {
      ElMessage.error(response.message || '发布失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('发布通知失败:', error)
      ElMessage.error('发布通知失败，请重试')
    }
  } finally {
    submitting.value = false
  }
}

const handleReset = () => {
  if (notificationFormRef.value) {
    notificationFormRef.value.resetFields()
  }
  Object.assign(notificationForm, {
    title: '',
    content: '',
    type: 'system',
    priority: 'normal'
  })
}

const refreshHistory = async () => {
  try {
    // 获取历史通知（这里应该实现管理员查看所有历史通知的API）
    // 暂时使用空数组，等后端实现了getAllSystemNotifications接口
    notificationHistory.value = []
  } catch (error) {
    console.error('获取通知历史失败:', error)
    ElMessage.error('获取通知历史失败')
  }
}

const viewNotification = (notification) => {
  selectedNotification.value = notification
  detailDialogVisible.value = true
}

// 辅助方法
const getTypeTagType = (type) => {
  const typeMap = {
    'system': 'info',
    'activity': 'success',
    'maintenance': 'warning',
    'security': 'danger'
  }
  return typeMap[type] || 'info'
}

const getTypeText = (type) => {
  const typeMap = {
    'system': '系统公告',
    'activity': '活动通知',
    'maintenance': '维护通知',
    'security': '安全提醒'
  }
  return typeMap[type] || type
}

const getPriorityTagType = (priority) => {
  const priorityMap = {
    'low': 'info',
    'normal': 'primary',
    'high': 'danger'
  }
  return priorityMap[priority] || 'info'
}

const getPriorityText = (priority) => {
  const priorityMap = {
    'low': '低',
    'normal': '普通',
    'high': '高'
  }
  return priorityMap[priority] || priority
}

const formatDateTime = (dateTimeStr) => {
  if (!dateTimeStr) return ''
  return new Date(dateTimeStr).toLocaleString('zh-CN')
}

// 生命周期
onMounted(() => {
  refreshHistory()
})
</script>

<style scoped>
.admin-notification-page {
  max-width: 800px;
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

.notification-form-card {
  margin-bottom: 30px;
}

.history-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.history-header h3 {
  margin: 0;
  font-size: 16px;
  color: #303133;
}

.notification-meta {
  display: flex;
  align-items: center;
}

.notification-content {
  background: #f5f7fa;
  padding: 15px;
  border-radius: 6px;
  margin: 10px 0;
}

.notification-stats {
  color: #606266;
  font-size: 14px;
}

.ml-2 {
  margin-left: 8px;
}

.ml-3 {
  margin-left: 12px;
}

.mt-4 {
  margin-top: 16px;
}
</style>