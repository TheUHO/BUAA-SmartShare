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
      label-position="top"
      class="publish-form"
    >
      <!-- 发布物品信息 -->
      <el-card class="form-section publish-big-card">
        <template #header>
          <div class="publish-big-header">
            <h3>物品信息</h3>
            <div class="header-sub"></div>
          </div>
        </template>

        <!-- 基本信息 行 -->
        <div class="section-sub">
          <h4>基本信息</h4>
          <el-form-item label="物品名称" prop="name" required>
            <el-input v-model="formData.name" placeholder="请输入物品名称" maxlength="50" show-word-limit style="width: 100%;" />
          </el-form-item>

          <el-row :gutter="40">
            <el-col :span="9">
              <el-form-item label="分类" prop="category" required>
                <el-select v-model="formData.category" placeholder="请选择物品分类" style="width: 100%;">
                  <el-option v-for="category in categories" :key="category.value" :label="category.label" :value="category.value" />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :span="15">
              <el-form-item label="校区 / 位置">
                <el-row :gutter="10" style="margin: 0; width: 100%;">
                  <el-col :span="8">
                    <el-form-item prop="campus" required style="margin:0">
                      <el-select v-model="formData.campus" placeholder="校区" style="width: 100%;">
                        <el-option label="学院路校区" value="xueyuanlu" />
                        <el-option label="沙河校区" value="shahe" />
                      </el-select>
                    </el-form-item>
                  </el-col>
                  <el-col :span="16">
                    <el-form-item prop="location" style="margin:0">
                      <el-input v-model="formData.location" placeholder="如：宿舍楼号、教学楼等" maxlength="100" style="width: 100%;" />
                    </el-form-item>
                  </el-col>
                </el-row>
              </el-form-item>
            </el-col>
          </el-row>

          <el-row :gutter="40">
            <el-col :span="9">
              <el-form-item label="物品图片" prop="image_urls" required>
                <div class="image-upload-container">
                  <el-upload class="image-uploader" :action="''" :http-request="handleImageUpload" :before-upload="beforeImageUpload" :on-success="onImageSuccess" :show-file-list="false" :disabled="imageUploading" multiple>
                    <template #default>
                      <div v-if="formData.image_urls && formData.image_urls.length > 0" class="carousel-preview">
                        <el-carousel height="240px" arrow="always">
                          <el-carousel-item v-for="(img, idx) in formData.image_urls" :key="idx">
                            <div class="carousel-image-wrapper">
                              <img :src="img" class="uploaded-image" />
                              <el-button class="remove-image-btn" type="danger" size="mini" @click.stop.prevent="removeImage(idx)">删除</el-button>
                            </div>
                          </el-carousel-item>
                        </el-carousel>
                      </div>
                      <div v-else class="upload-placeholder">
                        <el-icon v-if="!imageUploading" class="upload-icon"><Plus /></el-icon>
                        <el-icon v-else class="upload-icon loading"><Loading /></el-icon>
                        <div class="upload-text">{{ imageUploading ? '上传中...' : '点击或拖拽上传图片（可多张）' }}</div>
                      </div>
                    </template>
                  </el-upload>
                  <div class="upload-tips"><p>• 支持 JPG、PNG、GIF、WebP 格式</p><p>• 图片大小不超过 5MB，最多 8 张</p></div>
                </div>
              </el-form-item>
            </el-col>
            <el-col :span="15">
              <el-form-item label="物品描述" prop="description" required>
                <el-input v-model="formData.description" type="textarea" :rows="14" placeholder="请详细描述物品" maxlength="500" show-word-limit />
              </el-form-item>
            </el-col>
          </el-row>
        </div>

        <!-- 租赁信息 行 -->
        <div class="section-sub">
          <h4>租赁信息</h4>
          <el-row :gutter="20">
            <el-col :span="6">
              <el-form-item label="租金" prop="rentPrice" required>
                <el-input-number v-model="formData.rentPrice" :min="1" :max="9999" :precision="2" style="width:100%" />
              </el-form-item>
            </el-col>
            <el-col :span="6">
              <el-form-item label="押金" prop="deposit" required>
                <el-input-number v-model="formData.deposit" :min="0" :max="99999" :precision="2" style="width:100%" />
              </el-form-item>
            </el-col>
            <el-col :span="6">
              <el-form-item label="最短租期" prop="minDays">
                <el-input-number v-model="formData.minDays" :min="1" :max="30" style="width:100%" />
              </el-form-item>
            </el-col>
            <el-col :span="6">
              <el-form-item label="最长租期" prop="maxDays">
                <el-input-number v-model="formData.maxDays" :min="1" :max="365" style="width:100%" />
              </el-form-item>
            </el-col>
          </el-row>
        </div>

        <!-- 其他设置 行 -->
        <div class="section-sub">
          <h4>其他设置</h4>
          <el-row :gutter="40">
            <el-col :span="9">
              <el-form-item label="交付方式">
                <el-checkbox-group v-model="formData.deliveryMethods">
                  <el-checkbox value="face_to_face">面交</el-checkbox>
                  <el-checkbox value="pickup">自取</el-checkbox>
                  <el-checkbox value="delivery">配送（费用另计）</el-checkbox>
                </el-checkbox-group>
              </el-form-item>
            </el-col>
            <el-col :span="15">
              <el-form-item label="备注">
                <el-input v-model="formData.notes" type="textarea" :rows="1" placeholder="其他需要说明的信息（可选）" maxlength="200" show-word-limit />
              </el-form-item>
            </el-col>
          </el-row>

          <div class="agree-row">
            <el-checkbox v-model="formData.agreeTerms" class="agree-checkbox">我已阅读并同意
              <span class="agreement-link" @click="publishAgreementVisible = true">发布协议</span>与
              <span class="agreement-link" @click="serviceTermsVisible = true">服务条款</span>
            </el-checkbox>
          </div>
        </div>
      </el-card>

      <!-- 发布协议弹窗 -->
      <el-dialog v-model="publishAgreementVisible" title="发布协议" width="600px" append-to-body>
        <div class="agreement-content">
          <h4>1. 物品信息真实性</h4>
          <p>用户在发布物品时，必须保证所填写的物品名称、描述、图片等信息真实、准确、完整。严禁发布虚假信息或误导性描述。</p>
          <h4>2. 物品合法性保证</h4>
          <p>用户保证对所发布的物品拥有合法的处分权。严禁发布任何违反国家法律法规、侵犯他人知识产权或违禁的物品。</p>
          <h4>3. 交易风险提示</h4>
          <p>本平台仅提供信息发布与撮合服务。用户应自行核实交易对方的身份及物品状况，并承担租赁过程中的损坏、丢失等风险。</p>
          <h4>4. 平台审核与管理</h4>
          <p>平台有权对用户发布的内容进行审核。对于违反协议的内容，平台有权不经通知直接采取删除、屏蔽或限制账号功能等措施。</p>
        </div>
        <template #footer>
          <el-button type="primary" @click="publishAgreementVisible = false">确 定</el-button>
        </template>
      </el-dialog>

      <!-- 服务条款弹窗 -->
      <el-dialog v-model="serviceTermsVisible" title="服务条款" width="600px" append-to-body>
        <div class="agreement-content">
          <h4>1. 服务说明</h4>
          <p>智享·BUAA 是一个校园闲置物品租赁分享平台。我们致力于为北航校友提供便捷、安全的资源共享环境。</p>
          <h4>2. 用户行为规范</h4>
          <p>用户在使用本服务时，应遵守法律法规及校园管理规定，不得利用本平台从事任何非法活动或损害他人利益的行为。</p>
          <h4>3. 隐私保护</h4>
          <p>平台将严格保护用户的个人隐私信息。除法律规定或用户授权外，平台不会向第三方泄露用户的联系方式等敏感数据。</p>
          <h4>4. 免责声明</h4>
          <p>因不可抗力、网络故障或第三方原因导致的服务中断或数据丢失，平台不承担法律责任。用户应妥善保管账号密码。</p>
        </div>
        <template #footer>
          <el-button type="primary" @click="serviceTermsVisible = false">确 定</el-button>
        </template>
      </el-dialog>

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

// 协议弹窗控制
const publishAgreementVisible = ref(false)
const serviceTermsVisible = ref(false)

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

    // 处理图片（多图支持）
    if (item.image_urls && item.image_urls.length > 0) {
      formData.image_urls = Array.isArray(item.image_urls)
        ? item.image_urls
        : (typeof item.image_urls === 'string' ? JSON.parse(item.image_urls) : [])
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
  image_urls: [], // 多图 URL 列表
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
  image_urls: [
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

    const url = response.data.url
    // 推入图片数组（保持顺序）
    if (!formData.image_urls) formData.image_urls = []
    formData.image_urls.push(url)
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

// 移除已上传的图片
const removeImage = (idx) => {
  if (!formData.image_urls) return
  formData.image_urls.splice(idx, 1)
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

    if (!formData.image_urls || formData.image_urls.length === 0) {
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
      image_urls: formData.image_urls || []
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
  max-width: 1200px;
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

.publish-big-card { max-width: 1200px; margin: 0 auto; }
.publish-big-header { display:flex; justify-content:space-between; align-items:center }
.publish-big-header .header-sub { color:#909399; font-size:13px }
.section-sub { padding: 14px 0; border-bottom: 1px dashed #eef2f6; margin-bottom: 12px }
.section-sub h4 { margin: 0 0 16px 0; font-size:15px; color: #606266; font-weight: 600; }
.publish-form :deep(.el-form-item__label) {
  font-weight: 600;
  color: #303133;
  padding-bottom: 8px;
}

.agree-row { display:flex; justify-content:center; margin-top:8px }
.agree-row .agree-checkbox { font-size:13px }

.agreement-link {
  color: #409eff;
  cursor: pointer;
  margin: 0 4px;
  transition: color 0.2s;
}

.agreement-link:hover {
  color: #66b1ff;
  text-decoration: underline;
}

.agreement-content {
  max-height: 400px;
  overflow-y: auto;
  padding: 0 10px;
}

.agreement-content h4 {
  margin: 16px 0 8px 0;
  color: #303133;
}

.agreement-content p {
  line-height: 1.6;
  color: #606266;
  font-size: 14px;
  margin-bottom: 12px;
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
  width: 100%;
}

.image-uploader {
  width: 100%;
}

.image-uploader :deep(.el-upload) {
  border: 1px dashed #d9d9d9;
  border-radius: 8px;
  cursor: pointer;
  position: relative;
  overflow: hidden;
  transition: all 0.3s;
  width: 100%;
  min-height: 240px;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: #fafafa;
}

.image-uploader :deep(.el-upload:hover) {
  border-color: #409eff;
  background-color: #f5f7fa;
}

.uploaded-image {
  width: 100%;
  height: 100%;
  object-fit: contain;
  background-color: #f0f2f5;
}

.upload-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: #909399;
  padding: 20px;
}

.upload-icon {
  font-size: 32px;
  margin-bottom: 12px;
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
  text-align: center;
  line-height: 1.4;
}

.upload-tips {
  color: #909399;
  font-size: 12px;
  line-height: 1.6;
  background: #f8f9fb;
  padding: 10px 12px;
  border-radius: 6px;
}

.carousel-preview {
  width: 100%;
}
.carousel-image-wrapper { position: relative; display:flex; align-items:center; justify-content:center; height:240px; background-color: #f0f2f5; }
.carousel-image-wrapper img.uploaded-image { width:100%; height:100%; object-fit:contain }
.remove-image-btn { position:absolute; top:8px; right:8px; background: rgba(245, 108, 108, 0.8); color:white; border: none; }
.remove-image-btn:hover { background: rgba(245, 108, 108, 1); }

.delivery-checkbox-group {
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding: 5px 0;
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