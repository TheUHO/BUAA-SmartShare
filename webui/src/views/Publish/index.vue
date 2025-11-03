<template>
  <div class="publish-page">
    <div class="page-header">
      <h1>{{ isEdit ? '编辑物品' : '发布物品' }}</h1>
      <p>分享您的闲置物品，赚取收益</p>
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
      </el-card>

      <!-- 图片上传 -->
      <el-card class="form-section">
        <template #header>
          <h3>物品图片</h3>
        </template>

        <el-form-item label="上传图片" required>
          <el-upload
            :file-list="fileList"
            action="#"
            list-type="picture-card"
            :auto-upload="false"
            :limit="6"
            accept="image/*"
            @preview="handlePreview"
            @remove="handleRemove"
            @change="handleFileChange"
          >
            <el-icon><Plus /></el-icon>
          </el-upload>
          <div class="upload-tip">
            建议上传3-6张图片，第一张将作为封面图，支持JPG、PNG格式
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

        <el-form-item label="交易方式">
          <el-checkbox-group v-model="formData.deliveryMethods">
            <el-checkbox label="face_to_face">面交</el-checkbox>
            <el-checkbox label="delivery">配送</el-checkbox>
            <el-checkbox label="pickup">自提</el-checkbox>
          </el-checkbox-group>
        </el-form-item>

        <el-form-item label="备注信息">
          <el-input
            v-model="formData.notes"
            type="textarea"
            :rows="3"
            placeholder="其他需要说明的信息（选填）"
            maxlength="200"
            show-word-limit
          />
        </el-form-item>

        <el-form-item>
          <el-checkbox v-model="formData.agreeTerms">
            我已阅读并同意《物品发布协议》和《平台服务条款》
          </el-checkbox>
        </el-form-item>
      </el-card>

      <!-- 操作按钮 -->
      <div class="form-actions">
        <el-button @click="handleCancel">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitLoading">
          {{ isEdit ? '保存修改' : '发布物品' }}
        </el-button>
      </div>
    </el-form>

    <!-- 图片预览对话框 -->
    <el-dialog v-model="previewVisible" title="图片预览">
      <img :src="previewImage" style="width: 100%" alt="preview" />
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'

const router = useRouter()
const route = useRoute()

const formRef = ref()
const submitLoading = ref(false)
const previewVisible = ref(false)
const previewImage = ref('')
const fileList = ref([])

// 是否编辑模式
const isEdit = ref(!!route.query.edit)

// 分类选项
const categories = ref([
  { value: 'electronics', label: '数码产品' },
  { value: 'appliances', label: '生活电器' },
  { value: 'sports', label: '运动器材' },
  { value: 'study', label: '学习用品' },
  { value: 'transport', label: '交通工具' },
  { value: 'other', label: '其他' }
])

// 表单数据
const formData = reactive({
  name: '',
  category: '',
  description: '',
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
  ]
}

// 图片处理
const handlePreview = (file) => {
  previewImage.value = file.url
  previewVisible.value = true
}

const handleRemove = (file, fileList) => {
  console.log('移除图片:', file)
}

const handleFileChange = (file, fileList) => {
  // 更新文件列表
  fileList.value = fileList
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

    if (fileList.value.length === 0) {
      ElMessage.warning('请至少上传一张图片')
      return
    }

    submitLoading.value = true

    // 模拟提交
    await new Promise(resolve => setTimeout(resolve, 2000))

    ElMessage.success(isEdit.value ? '修改成功' : '发布成功')
    router.push('/profile?tab=items')

  } catch (error) {
    console.log('表单验证失败:', error)
  } finally {
    submitLoading.value = false
  }
}

const handleCancel = () => {
  router.back()
}

// 编辑模式数据加载
const loadEditData = () => {
  if (isEdit.value) {
    // 模拟加载编辑数据
    Object.assign(formData, {
      name: '索尼微单相机A7III',
      category: 'electronics',
      description: '全画幅相机，成色9成新，配有两枚镜头',
      rentPrice: 150,
      deposit: 3000,
      minDays: 1,
      maxDays: 7,
      deliveryMethods: ['face_to_face', 'delivery'],
      notes: '需要提供有效证件',
      agreeTerms: true
    })
  }
}

onMounted(() => {
  loadEditData()
})
</script>

<style scoped>
.publish-page {
  padding: 20px;
  max-width: 800px;
  margin: 0 auto;
}

.page-header h1 {
  margin: 0 0 8px 0;
  color: #303133;
}

.page-header p {
  margin: 0 0 24px 0;
  color: #909399;
}

.publish-form {
  background: white;
  border-radius: 8px;
  padding: 24px;
}

.form-section {
  margin-bottom: 24px;
}

.form-section h3 {
  margin: 0;
  color: #303133;
  font-size: 16px;
}

.unit {
  margin-left: 8px;
  color: #909399;
}

.upload-tip {
  margin-top: 8px;
  color: #909399;
  font-size: 12px;
}

.form-actions {
  text-align: center;
  padding-top: 24px;
  border-top: 1px solid #f0f0f0;
}

.form-actions .el-button {
  margin: 0 12px;
  min-width: 100px;
}

:deep(.el-upload--picture-card) {
  width: 100px;
  height: 100px;
}

:deep(.el-upload-list--picture-card .el-upload-list__item) {
  width: 100px;
  height: 100px;
}
</style>