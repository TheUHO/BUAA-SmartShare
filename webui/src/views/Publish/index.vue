<template>
  <div class="publish-page">
    <div class="page-header">
      <h1>{{ isEditMode ? '编辑物品' : '发布物品' }}</h1>
      <p>{{ isEditMode ? '修改您的物品信息' : '分享您的闲置物品，赚取收益' }}</p>
    </div>

    <el-form
      ref="formRef"
      :model="formData"
      :rules="rules"
      label-width="100px"
      class="publish-form"
    >
      <!-- 基本信息 -->
      <el-card class="form-section">
        <template #header>
          <h3>基本信息</h3>
        </template>

        <el-form-item label="物品名称" prop="name" required>
          <el-input
            v-model="formData.name"
            placeholder="请输入物品名称"
            maxlength="50"
            show-word-limit
          />
        </el-form-item>

        <el-form-item label="分类" prop="category" required>
          <el-select v-model="formData.category" placeholder="请选择物品分类" style="width: 100%;">
            <el-option
              v-for="category in categories"
              :key="category.value"
              :label="category.label"
              :value="category.value"
            />
          </el-select>
        </el-form-item>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="所在校区" prop="campus" required>
              <el-select v-model="formData.campus" placeholder="请选择校区" style="width: 100%;">
                <el-option label="学院路校区" value="xueyuanlu" />
                <el-option label="沙河校区" value="shahe" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="具体位置" prop="location">
              <el-input
                v-model="formData.location"
                placeholder="如：宿舍楼号、教学楼等"
                maxlength="100"
              />
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item label="物品描述" prop="description" required>
          <el-input
            v-model="formData.description"
            type="textarea"
            :rows="4"
            placeholder="请详细描述物品的特点、规格、使用说明等"
            maxlength="500"
            show-word-limit
          />
        </el-form-item>

        <el-form-item label="物品图片" prop="image" required>
          <div class="image-upload-container">
            <el-upload
              class="image-uploader"
              :action="''"
              :http-request="handleImageUpload"
              :before-upload="beforeImageUpload"
              :on-success="onImageSuccess"
              :show-file-list="false"
              :disabled="imageUploading"
            >
              <img v-if="formData.image" :src="formData.image" class="uploaded-image" />
              <div v-else class="upload-placeholder">
                <el-icon v-if="!imageUploading" class="upload-icon"><Plus /></el-icon>
                <el-icon v-else class="upload-icon loading"><Loading /></el-icon>
                <div class="upload-text">
                  {{ imageUploading ? '上传中...' : '点击上传图片' }}
                </div>
              </div>
            </el-upload>
            <div class="upload-tips">
              <p>• 支持 JPG、PNG、GIF、WebP 格式</p>
              <p>• 图片大小不超过 5MB</p>
              <p>• 建议尺寸：800x600 像素</p>
            </div>
            <div v-if="imageUploadProgress > 0 && imageUploadProgress < 100" class="upload-progress">
              <el-progress :percentage="imageUploadProgress" />
            </div>
          </div>
        </el-form-item>
      </el-card>

      <!-- 租赁信息 -->
      <el-card class="form-section">
        <template #header>
          <h3>租赁信息</h3>
        </template>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="租金" prop="rentPrice" required>
              <el-input-number
                v-model="formData.rentPrice"
                :min="1"
                :max="9999"
                :precision="2"
                style="width: 100%;"
              />
              <span class="unit">元/天</span>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="押金" prop="deposit" required>
              <el-input-number
                v-model="formData.deposit"
                :min="0"
                :max="99999"
                :precision="2"
                style="width: 100%;"
              />
              <span class="unit">元</span>
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="最短租期" prop="minDays">
              <el-input-number
                v-model="formData.minDays"
                :min="1"
                :max="30"
                style="width: 100%;"
              />
              <span class="unit">天</span>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="最长租期" prop="maxDays">
              <el-input-number
                v-model="formData.maxDays"
                :min="1"
                :max="365"
                style="width: 100%;"
              />
              <span class="unit">天</span>
            </el-form-item>
          </el-col>
        </el-row>
      </el-card>

      <!-- 其他设置 -->
      <el-card class="form-section">
        <template #header>
          <h3>其他设置</h3>
        </template>

        <el-form-item label="交付方式">
          <el-checkbox-group v-model="formData.deliveryMethods">
            <el-checkbox value="face_to_face">面交</el-checkbox>
            <el-checkbox value="pickup">自取</el-checkbox>
            <el-checkbox value="delivery">配送（费用另计）</el-checkbox>
          </el-checkbox-group>
        </el-form-item>

        <el-form-item label="备注">
          <el-input
            v-model="formData.notes"
            type="textarea"
            :rows="3"
            placeholder="其他需要说明的信息（可选）"
            maxlength="200"
            show-word-limit
          />
        </el-form-item>

        <el-form-item prop="agreeTerms" required>
          <el-checkbox v-model="formData.agreeTerms" required>
            我已阅读并同意《发布协议》和《服务条款》
          </el-checkbox>
        </el-form-item>
      </el-card>

      <!-- 操作按钮 -->
      <div class="form-actions">
        <el-button @click="handleCancel">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitLoading">
          {{ isEditMode ? '保存修改' : '发布物品' }}
        </el-button>
      </div>
    </el-form>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Loading } from '@element-plus/icons-vue'
import { itemApi } from '@/api'
import { uploadApi } from '@/api'
import { useUserStore } from '@/store/user'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const formRef = ref()
const submitLoading = ref(false)

// 编辑模式
const isEditMode = ref(false)
const editItemId = ref(null)

// 图片上传状态
const imageUploading = ref(false)
const imageUploadProgress = ref(0)

// 加载物品数据（编辑模式）
const loadItemData = async (iid) => {
  try {
    const response = await itemApi.getItemById(iid)
    const item = response.data

    // 填充表单数据
    formData.name = item.title || ''
    formData.category = item.cid || null
    formData.description = item.description || ''
    formData.campus = item.campus || ''
    formData.location = item.location || ''
    formData.rentPrice = item.daily_rent || null
    formData.deposit = item.deposit || null
    // 使用默认值，因为数据库中没有这些字段
    formData.minDays = 1
    formData.maxDays = 30
    formData.deliveryMethods = ['face_to_face']
    formData.notes = ''

    // 处理图片
    if (item.image_urls && item.image_urls.length > 0) {
      formData.image = typeof item.image_urls === 'string'
        ? JSON.parse(item.image_urls)[0]
        : item.image_urls[0]
    }

    // 编辑模式不需要重新同意条款
    formData.agreeTerms = true

    ElMessage.success('物品信息加载成功')
  } catch (error) {
    console.error('加载物品信息失败:', error)
    ElMessage.error('加载物品信息失败')
    router.push('/profile?tab=items')
  }
}

// 页面初始化
onMounted(() => {
  // 检查是否为编辑模式
  if (route.query.edit) {
    isEditMode.value = true
    editItemId.value = parseInt(route.query.edit)
    loadItemData(editItemId.value)
  }
})

// 分类选项（需要与后端分类ID对应）
const categories = ref([
  { value: 1, label: '数码产品' },
  { value: 2, label: '生活电器' },
  { value: 3, label: '运动器材' },
  { value: 4, label: '学习用品' },
  { value: 5, label: '交通工具' },
  { value: 6, label: '其他' }
])

// 表单数据
const formData = reactive({
  name: '',
  category: null, // 改为数字类型对应cid
  description: '',
  campus: '',
  location: '',
  image: '', // 图片URL
  rentPrice: null,
  deposit: null,
  minDays: 1,
  maxDays: 30,
  deliveryMethods: ['face_to_face'],
  notes: '',
  agreeTerms: false
})

// 表单验证规则
const rules = {
  name: [
    { required: true, message: '请输入物品名称', trigger: 'blur' },
    { min: 2, max: 50, message: '长度在 2 到 50 个字符', trigger: 'blur' }
  ],
  category: [
    { required: true, message: '请选择物品分类', trigger: 'change' }
  ],
  campus: [
    { required: true, message: '请选择所在校区', trigger: 'change' }
  ],
  description: [
    { required: true, message: '请输入物品描述', trigger: 'blur' },
    { min: 10, max: 500, message: '长度在 10 到 500 个字符', trigger: 'blur' }
  ],
  rentPrice: [
    { required: true, message: '请输入租金', trigger: 'blur' },
    { type: 'number', min: 1, max: 9999, message: '租金必须在 1-9999 元之间', trigger: 'blur' }
  ],
  deposit: [
    { required: true, message: '请输入押金', trigger: 'blur' },
    { type: 'number', min: 0, max: 99999, message: '押金必须在 0-99999 元之间', trigger: 'blur' }
  ],
  image: [
    { required: true, message: '请上传物品图片', trigger: 'change' }
  ],
  agreeTerms: [
    {
      validator: (rule, value, callback) => {
        if (!value) {
          callback(new Error('请同意发布协议和服务条款'))
        } else {
          callback()
        }
      },
      trigger: 'change'
    }
  ]
}

// 图片上传前验证
const beforeImageUpload = (file) => {
  const isValidType = ['image/jpeg', 'image/jpg', 'image/png', 'image/gif', 'image/webp'].includes(file.type)
  const isLt5M = file.size / 1024 / 1024 < 5

  if (!isValidType) {
    ElMessage.error('只能上传 JPG、PNG、GIF、WebP 格式的图片!')
    return false
  }
  if (!isLt5M) {
    ElMessage.error('图片大小不能超过 5MB!')
    return false
  }
  return true
}

// 自定义上传处理
const handleImageUpload = async (options) => {
  const { file } = options

  try {
    imageUploading.value = true
    imageUploadProgress.value = 0

    const response = await uploadApi.uploadImage(file, (progress) => {
      imageUploadProgress.value = Math.round(progress * 100)
    })

    formData.image = response.data.url
    ElMessage.success('图片上传成功!')
  } catch (error) {
    console.error('图片上传失败:', error)
    ElMessage.error(error.response?.data?.error || '图片上传失败')
  } finally {
    imageUploading.value = false
    imageUploadProgress.value = 0
  }
}

// 上传成功回调
const onImageSuccess = () => {
  // 由 handleImageUpload 处理
}

// 表单提交
const handleSubmit = async () => {
  if (!formRef.value) return

  try {
    await formRef.value.validate()

    if (!formData.agreeTerms) {
      ElMessage.warning('请先同意发布协议和服务条款')
      return
    }

    if (!formData.image) {
      ElMessage.warning('请上传物品图片')
      return
    }

    // 检查用户登录状态
    if (!userStore.isLoggedIn || !userStore.userInfo?.uid) {
      ElMessage.error('请先登录')
      router.push('/login')
      return
    }

    // 确认操作
    const actionText = isEditMode.value ? '保存修改' : '发布'
    await ElMessageBox.confirm(
      `确认${actionText}此物品吗？${isEditMode.value ? '修改后的信息将更新。' : '发布后其他用户将能看到此信息。'}`,
      `确认${actionText}`,
      {
        confirmButtonText: `确认${actionText}`,
        cancelButtonText: '取消',
        type: 'info'
      }
    )

    submitLoading.value = true

    // 将前端数据转换为后端期望的格式
    const submitData = {
      cid: formData.category,
      title: formData.name,
      description: formData.description,
      campus: formData.campus,
      location: formData.location || '',
      daily_rent: formData.rentPrice,
      deposit: formData.deposit,
      image_urls: formData.image ? [formData.image] : []
    }

    // 新建模式需要 owner_uid
    if (!isEditMode.value) {
      submitData.owner_uid = userStore.userInfo.uid
    }

    let response
    if (isEditMode.value) {
      // 编辑模式：更新物品
      response = await itemApi.updateItem(editItemId.value, submitData)
      ElMessage.success('物品信息更新成功！')
    } else {
      // 新建模式：创建物品
      response = await itemApi.createItem(submitData)
      ElMessage.success('物品发布成功！')
    }

    // 延迟跳转，让用户看到成功消息
    setTimeout(() => {
      router.push('/profile?tab=items')
    }, 500)

  } catch (error) {
    if (error === 'cancel') {
      return // 用户取消操作
    }
    console.error(`${isEditMode.value ? '更新' : '发布'}失败:`, error)
    ElMessage.error(error.response?.data?.message || `${isEditMode.value ? '更新' : '发布'}失败，请重试`)
  } finally {
    submitLoading.value = false
  }
}

// 取消
const handleCancel = () => {
  const actionText = isEditMode.value ? '编辑' : '发布'
  ElMessageBox.confirm(
    `确认取消${actionText}吗？所有已填写的信息将丢失。`,
    `确认取消${actionText}`,
    {
      confirmButtonText: '确认',
      cancelButtonText: `继续${actionText}`,
      type: 'warning'
    }
  ).then(() => {
    router.push('/profile?tab=items')
  }).catch(() => {
    // 用户选择继续编辑
  })
}
</script>

<style scoped>
.publish-page {
  padding: 20px;
  max-width: 800px;
  margin: 0 auto;
}

.page-header {
  text-align: center;
  margin-bottom: 30px;
}

.page-header h1 {
  font-size: 24px;
  color: #303133;
  margin-bottom: 8px;
}

.page-header p {
  color: #909399;
  font-size: 14px;
}

.form-section {
  margin-bottom: 20px;
}

.form-section h3 {
  font-size: 16px;
  color: #303133;
  margin: 0;
}

.unit {
  margin-left: 8px;
  color: #909399;
  font-size: 14px;
}

.image-upload-container {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.image-uploader {
  width: 200px;
  height: 200px;
}

.image-uploader :deep(.el-upload) {
  border: 1px dashed #d9d9d9;
  border-radius: 6px;
  cursor: pointer;
  position: relative;
  overflow: hidden;
  transition: 0.2s;
  width: 200px;
  height: 200px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.image-uploader :deep(.el-upload:hover) {
  border-color: #409eff;
}

.uploaded-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.upload-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: #8c939d;
}

.upload-icon {
  font-size: 28px;
  margin-bottom: 8px;
}

.upload-icon.loading {
  animation: loading 2s linear infinite;
}

@keyframes loading {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.upload-text {
  font-size: 14px;
}

.upload-tips {
  color: #909399;
  font-size: 12px;
  line-height: 1.5;
}

.upload-tips p {
  margin: 2px 0;
}

.upload-progress {
  width: 200px;
}

.form-actions {
  display: flex;
  justify-content: center;
  gap: 20px;
  margin-top: 30px;
  padding-top: 20px;
  border-top: 1px solid #ebeef5;
}

.form-actions .el-button {
  padding: 12px 24px;
  font-size: 14px;
}
</style>