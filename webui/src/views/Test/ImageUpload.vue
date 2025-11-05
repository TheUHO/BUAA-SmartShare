<template>
  <div class="upload-test-page">
    <div class="page-header">
      <h1>图片上传测试</h1>
      <p>测试图片上传功能</p>
    </div>

    <el-card class="upload-card">
      <el-upload
        class="upload-demo"
        :action="''"
        :http-request="handleUpload"
        :before-upload="beforeUpload"
        :on-progress="onProgress"
        :on-success="onSuccess"
        :on-error="onError"
        :file-list="fileList"
        list-type="picture-card"
        :auto-upload="true"
      >
        <el-icon><Plus /></el-icon>
        <template #tip>
          <div class="el-upload__tip">
            只能上传 jpg/png/gif/webp 文件，且不超过 5MB
          </div>
        </template>
      </el-upload>

      <div v-if="uploadProgress > 0 && uploadProgress < 100" class="progress-info">
        <el-progress :percentage="uploadProgress" />
        <p>上传进度: {{ uploadProgress }}%</p>
      </div>

      <div v-if="uploadedImages.length > 0" class="uploaded-images">
        <h3>已上传的图片：</h3>
        <div class="image-list">
          <div v-for="image in uploadedImages" :key="image.filename" class="image-item">
            <img :src="image.url" :alt="image.filename" class="uploaded-img" />
            <p>文件名: {{ image.filename }}</p>
            <p>大小: {{ formatFileSize(image.size) }}</p>
            <el-button size="small" @click="copyUrl(image.url)">复制URL</el-button>
          </div>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { uploadApi } from '@/api'

// 响应式数据
const fileList = ref([])
const uploadProgress = ref(0)
const uploadedImages = ref([])

// 上传前检查
const beforeUpload = (file) => {
  const isImage = /^image\/(jpeg|jpg|png|gif|webp)$/.test(file.type)
  const isLt5M = file.size / 1024 / 1024 < 5

  if (!isImage) {
    ElMessage.error('只能上传 JPG、PNG、GIF、WebP 格式的图片!')
    return false
  }
  if (!isLt5M) {
    ElMessage.error('图片大小不能超过 5MB!')
    return false
  }
  return true
}

// 自定义上传方法
const handleUpload = async (options) => {
  try {
    uploadProgress.value = 0
    
    const response = await uploadApi.uploadImage(options.file, (progressEvent) => {
      if (progressEvent.total) {
        uploadProgress.value = Math.round((progressEvent.loaded * 100) / progressEvent.total)
      }
    })
    
    uploadedImages.value.push(response.data)
    ElMessage.success('图片上传成功!')
    uploadProgress.value = 100
    
    setTimeout(() => {
      uploadProgress.value = 0
    }, 1000)
    
  } catch (error) {
    console.error('上传失败:', error)
    ElMessage.error(error?.response?.data?.message || '上传失败')
    uploadProgress.value = 0
  }
}

// 上传进度
const onProgress = (event, file, fileList) => {
  console.log('上传进度:', event)
}

// 上传成功
const onSuccess = (response, file, fileList) => {
  console.log('上传成功:', response)
}

// 上传失败
const onError = (error, file, fileList) => {
  console.error('上传失败:', error)
}

// 格式化文件大小
const formatFileSize = (bytes) => {
  if (bytes === 0) return '0 Bytes'
  const k = 1024
  const sizes = ['Bytes', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}

// 复制URL
const copyUrl = async (url) => {
  try {
    await navigator.clipboard.writeText(url)
    ElMessage.success('URL已复制到剪贴板')
  } catch (error) {
    ElMessage.error('复制失败')
  }
}
</script>

<style scoped>
.upload-test-page {
  padding: 24px;
  max-width: 800px;
  margin: 0 auto;
}

.page-header {
  text-align: center;
  margin-bottom: 24px;
}

.upload-card {
  padding: 24px;
}

.upload-demo {
  margin-bottom: 24px;
}

.progress-info {
  margin: 16px 0;
  padding: 16px;
  background: #f5f7fa;
  border-radius: 8px;
}

.uploaded-images {
  margin-top: 24px;
}

.image-list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 16px;
  margin-top: 16px;
}

.image-item {
  border: 1px solid #dcdfe6;
  border-radius: 8px;
  padding: 16px;
  text-align: center;
}

.uploaded-img {
  width: 100%;
  height: 150px;
  object-fit: cover;
  border-radius: 4px;
  margin-bottom: 8px;
}

.image-item p {
  margin: 4px 0;
  font-size: 12px;
  color: #666;
}
</style>