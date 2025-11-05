<template>
  <div class="image-upload">
    <el-upload
      ref="uploadRef"
      class="upload-demo"
      :action="uploadUrl"
      :before-upload="beforeUpload"
      :on-success="handleSuccess"
      :on-error="handleError"
      :on-progress="handleProgress"
      :show-file-list="false"
      :disabled="uploading"
      accept="image/*"
    >
      <div class="upload-area" :class="{ uploading }">
        <img v-if="imageUrl" :src="imageUrl" class="preview-image" />
        <div v-else class="upload-placeholder">
          <el-icon class="upload-icon"><Plus /></el-icon>
          <div class="upload-text">点击上传图片</div>
          <div class="upload-hint">支持 JPG、PNG、GIF 格式，文件大小不超过 5MB</div>
        </div>
        
        <div v-if="uploading" class="upload-progress">
          <el-progress :percentage="uploadProgress" :show-text="false" />
          <div class="progress-text">上传中... {{ uploadProgress }}%</div>
        </div>
      </div>
    </el-upload>
    
    <div v-if="imageUrl" class="upload-actions">
      <el-button size="small" @click="clearImage">删除</el-button>
      <el-button size="small" type="primary" @click="$refs.uploadRef.$el.click()">
        重新上传
      </el-button>
    </div>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { uploadApi } from '@/api'

const props = defineProps({
  modelValue: {
    type: String,
    default: ''
  },
  disabled: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['update:modelValue'])

// 响应式数据
const uploadRef = ref()
const uploading = ref(false)
const uploadProgress = ref(0)
const imageUrl = ref(props.modelValue)

// 监听外部传入的值变化
watch(() => props.modelValue, (newVal) => {
  imageUrl.value = newVal
})

// 上传地址（实际不会用到，我们使用自定义上传）
const uploadUrl = '/api/upload/image/'

// 上传前的检查
const beforeUpload = (file) => {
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

  // 使用自定义上传
  handleCustomUpload(file)
  return false // 阻止默认上传
}

// 自定义上传
const handleCustomUpload = async (file) => {
  try {
    uploading.value = true
    uploadProgress.value = 0
    
    const response = await uploadApi.uploadImage(file, (progressEvent) => {
      if (progressEvent.total) {
        uploadProgress.value = Math.round((progressEvent.loaded * 100) / progressEvent.total)
      }
    })
    
    imageUrl.value = response.data.url
    emit('update:modelValue', response.data.url)
    ElMessage.success('图片上传成功')
  } catch (error) {
    console.error('上传失败:', error)
    ElMessage.error(error?.response?.data?.message || '图片上传失败')
  } finally {
    uploading.value = false
    uploadProgress.value = 0
  }
}

// 成功回调（不会被调用，但保留以防万一）
const handleSuccess = (response) => {
  if (response.status === 'success') {
    imageUrl.value = response.data.url
    emit('update:modelValue', response.data.url)
    ElMessage.success('图片上传成功')
  }
}

// 错误回调
const handleError = (error) => {
  console.error('上传失败:', error)
  ElMessage.error('图片上传失败')
}

// 进度回调
const handleProgress = (event) => {
  uploadProgress.value = Math.round((event.loaded * 100) / event.total)
}

// 清除图片
const clearImage = () => {
  imageUrl.value = ''
  emit('update:modelValue', '')
}
</script>

<style scoped>
.image-upload {
  width: 100%;
}

.upload-demo {
  width: 100%;
}

.upload-area {
  position: relative;
  width: 200px;
  height: 200px;
  border: 2px dashed #d9d9d9;
  border-radius: 8px;
  cursor: pointer;
  overflow: hidden;
  transition: all 0.3s;
}

.upload-area:hover {
  border-color: #409eff;
}

.upload-area.uploading {
  cursor: not-allowed;
  opacity: 0.8;
}

.preview-image {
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
  text-align: center;
  padding: 20px;
}

.upload-icon {
  font-size: 28px;
  margin-bottom: 12px;
}

.upload-text {
  font-size: 16px;
  margin-bottom: 8px;
}

.upload-hint {
  font-size: 12px;
  color: #a8abb2;
  line-height: 1.4;
}

.upload-progress {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  background: rgba(0, 0, 0, 0.7);
  color: white;
  padding: 8px;
}

.progress-text {
  font-size: 12px;
  text-align: center;
  margin-top: 4px;
}

.upload-actions {
  margin-top: 12px;
  display: flex;
  gap: 8px;
}

@media (max-width: 768px) {
  .upload-area {
    width: 150px;
    height: 150px;
  }
}
</style>