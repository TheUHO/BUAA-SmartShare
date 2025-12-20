<template>
  <div class="admin-users-page">
    <el-card class="management-card">
      <template #header>
        <div style="display:flex; justify-content:space-between; align-items:center;">
          <h3>用户管理</h3>
          <div>
            <el-button type="primary" @click="loadUsers">刷新</el-button>
          </div>
        </div>
      </template>

      <el-table :data="users" style="width:100%" v-loading="loading">
        <el-table-column prop="uid" label="UID" width="80"/>
        <el-table-column prop="username" label="用户名" width="120"/>
        <el-table-column prop="email" label="邮箱" width="180" show-overflow-tooltip/>
        <el-table-column prop="phone" label="手机号" width="120"/>
        <el-table-column prop="role" label="角色" width="100">
          <template #default="{ row }">
            <el-tag :type="row.role === 'admin' ? 'danger' : 'success'">{{ row.role === 'admin' ? '管理员' : '学生' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="is_active" label="状态" width="90">
          <template #default="{ row }">
            <el-tag :type="row.is_active ? 'success' : 'info'">{{ row.is_active ? '已激活' : '封禁' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作">
          <template #default="{ row }">
            <el-button size="small" @click="openEdit(row)">编辑</el-button>
            <el-button size="small" type="warning" @click="toggleBan(row)">{{ row.is_active ? '封禁' : '解封' }}</el-button>
            <el-button size="small" type="danger" @click="deleteUser(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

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

      <el-dialog title="编辑用户" v-model="editVisible" width="600px">
        <el-form :model="editForm" label-position="top">
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="用户名">
                <el-input v-model="editForm.username" />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="邮箱">
                <el-input v-model="editForm.email" />
              </el-form-item>
            </el-col>
          </el-row>
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="手机号">
                <el-input v-model="editForm.phone" />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="学号">
                <el-input v-model="editForm.student_id" />
              </el-form-item>
            </el-col>
          </el-row>
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="平台币">
                <el-input-number v-model="editForm.coin" :precision="2" :step="1" style="width:100%" />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="信用分">
                <el-input-number v-model="editForm.credit_score" :min="0" :max="100" style="width:100%" />
              </el-form-item>
            </el-col>
          </el-row>
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="角色">
                <el-select v-model="editForm.role" style="width:100%">
                  <el-option label="学生" value="student" />
                  <el-option label="管理员" value="admin" />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="账户状态">
                <el-switch v-model="editForm.is_active" active-text="激活" inactive-text="封禁" />
              </el-form-item>
            </el-col>
          </el-row>
        </el-form>
        <template #footer>
          <el-button @click="editVisible = false">取消</el-button>
          <el-button type="primary" @click="submitEdit">保存</el-button>
        </template>
      </el-dialog>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { userApi } from '@/api'

const users = ref([])
const loading = ref(false)
const editVisible = ref(false)
const editForm = ref({})

const currentPage = ref(1)
const pageSize = ref(20)
const total = ref(0)

const loadUsers = async () => {
  loading.value = true
  try {
    const resp = await userApi.getUsers({
      limit: pageSize.value,
      offset: (currentPage.value - 1) * pageSize.value
    })
    // 后端返回格式为 { status: 'success', data: [...], total: ... }
    users.value = (resp && resp.data) ? resp.data : []
    total.value = resp?.total || 0
  } catch (e) {
    console.error('加载用户失败', e)
    ElMessage.error('加载用户失败')
  } finally {
    loading.value = false
  }
}

const handleSizeChange = (val) => {
  pageSize.value = val
  loadUsers()
}

const handleCurrentChange = (val) => {
  currentPage.value = val
  loadUsers()
}

const openEdit = (row) => {
  editForm.value = { ...row }
  editVisible.value = true
}

const submitEdit = async () => {
  try {
    const uid = editForm.value.uid
    const data = {
      username: editForm.value.username,
      email: editForm.value.email,
      phone: editForm.value.phone,
      student_id: editForm.value.student_id,
      coin: editForm.value.coin,
      credit_score: editForm.value.credit_score,
      role: editForm.value.role,
      is_active: editForm.value.is_active
    }
    const resp = await userApi.updateUser(uid, data)
    if (resp && resp.status === 'success') {
      ElMessage.success('更新成功')
      editVisible.value = false
      await loadUsers()
    } else {
      ElMessage.error(resp?.message || '更新失败')
    }
  } catch (e) {
    console.error('更新用户失败', e)
    ElMessage.error('更新用户失败')
  }
}

const toggleBan = async (row) => {
  try {
    const action = row.is_active ? '封禁' : '解封'
    await ElMessageBox.confirm(`确定要${action} 用户 ${row.username} 吗？`, '确认', { type: 'warning' })
    const data = { is_active: !row.is_active }
    const resp = await userApi.updateUser(row.uid, data)
    if (resp && resp.status === 'success') {
      ElMessage.success(`${action}成功`)
      await loadUsers()
    } else {
      ElMessage.error(resp?.message || `${action}失败`)
    }
  } catch (e) {
    // cancel
  }
}

const deleteUser = async (row) => {
  try {
    await ElMessageBox.confirm(`确定要删除用户 ${row.username} 吗？`, '确认', { type: 'warning' })
    const resp = await userApi.deleteUser(row.uid)
    if (resp && resp.status === 'success') {
      ElMessage.success('用户已删除')
    } else {
      ElMessage.info('已发送删除请求')
    }
  } catch (e) {}
}

onMounted(() => {
  loadUsers()
})
</script>

<style scoped>
.admin-users-page {
  padding: 20px;
  display: flex;
  justify-content: center;
}

.management-card {
  width: 1200px;
  max-width: 100%;
}
</style>
