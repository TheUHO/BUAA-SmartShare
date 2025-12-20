<template>
  <div class="admin-items-page">
    <el-card class="management-card">
      <template #header>
        <div style="display:flex; justify-content:space-between; align-items:center;">
          <h3>物品管理</h3>
          <div>
            <el-button type="primary" @click="loadItems">刷新</el-button>
          </div>
        </div>
      </template>

      <el-table :data="items" style="width:100%" v-loading="loading">
        <el-table-column prop="iid" label="IID" width="100"/>
        <el-table-column prop="title" label="标题"/>
        <el-table-column prop="owner_username" label="物主" width="160"/>
        <el-table-column prop="status" label="状态" width="120">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)">{{ getStatusLabel(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="260">
          <template #default="{ row }">
            <el-button size="small" @click="openEdit(row)">编辑</el-button>
            <el-button size="small" type="warning" @click="toggleStatus(row)">{{ row.status === 'available' ? '下架' : '上架' }}</el-button>
            <el-button size="small" type="danger" @click="deleteItem(row)">删除</el-button>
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
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { itemApi } from '@/api'

const router = useRouter()
const items = ref([])
const loading = ref(false)

const currentPage = ref(1)
const pageSize = ref(20)
const total = ref(0)

const loadItems = async () => {
  loading.value = true
  try {
    const resp = await itemApi.getItems({
      limit: pageSize.value,
      offset: (currentPage.value - 1) * pageSize.value
    })
    items.value = (resp && resp.data) ? resp.data : []
    total.value = resp?.total || 0
  } catch (e) {
    console.error('加载物品失败', e)
    ElMessage.error('加载物品失败')
  } finally {
    loading.value = false
  }
}

const handleSizeChange = (val) => {
  pageSize.value = val
  loadItems()
}

const handleCurrentChange = (val) => {
  currentPage.value = val
  loadItems()
}

const getStatusLabel = (status) => {
  const map = {
    'available': '可租',
    'rented': '已租',
    'pending': '待审',
    'rejected': '驳回',
    'offline': '下架',
    'under_maintenance': '维护中'
  }
  return map[status] || status
}

const getStatusType = (status) => {
  const map = {
    'available': 'success',
    'rented': 'info',
    'pending': 'warning',
    'rejected': 'danger',
    'offline': 'info',
    'under_maintenance': 'danger'
  }
  return map[status] || ''
}

const openEdit = (row) => {
  // 复用用户界面的物品编辑功能
  router.push({ path: '/publish', query: { edit: row.iid } })
}

const toggleStatus = async (row) => {
  try {
    const newStatus = row.status === 'available' ? 'under_maintenance' : 'available'
    const action = row.status === 'available' ? '下架' : '上架'
    await ElMessageBox.confirm(`确定要${action}物品 ${row.title} 吗？`, '确认', { type: 'warning' })

    const resp = await itemApi.updateItem(row.iid, { status: newStatus })
    if (resp && resp.status === 'success') {
      ElMessage.success(`${action}成功`)
      await loadItems()
    } else {
      ElMessage.error(resp?.message || `${action}失败`)
    }
  } catch (e) {}
}

const deleteItem = async (row) => {
  try {
    await ElMessageBox.confirm(`确定要删除物品 ${row.title} 吗？此操作不可恢复！`, '警告', {
      confirmButtonText: '确定删除',
      cancelButtonText: '取消',
      type: 'danger'
    })

    const resp = await itemApi.deleteItem(row.iid)
    if (resp && resp.status === 'success') {
      ElMessage.success('删除成功')
      await loadItems()
    } else {
      ElMessage.error(resp?.message || '删除失败')
    }
  } catch (e) {}
}

onMounted(() => {
  loadItems()
})
</script>

<style scoped>
.admin-items-page {
  padding: 20px;
  display: flex;
  justify-content: center;
}

.management-card {
  width: 1200px;
  max-width: 100%;
}
</style>
