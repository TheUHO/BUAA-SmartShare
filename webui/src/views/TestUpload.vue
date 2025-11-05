<template>
  <div class="test-upload">
    <el-card>
      <template #header>
        <span>图片上传测试</span>
      </template>
      
      <div class="upload-section">
        <el-upload
          class="avatar-uploader"
          :action="uploadUrl"
          :show-file-list="false"
          :before-upload="beforeUpload"
          :http-request="handleUpload"
          :disabled="uploading"
        >
          <img v-if="imageUrl" :src="imageUrl" class="avatar" />
          <el-icon v-else class="avatar-uploader-icon">
            <Plus />
          </el-icon>
        </el-upload>
        
        <div v-if="uploading" class="upload-progress">
          <el-progress :percentage="uploadProgress" />
          <p>上传中... {{ uploadProgress }}%</p>
        </div>
        
        <div v-if="uploadResult" class="upload-result">
          <h3>上传结果：</h3>
          <pre>{{ JSON.stringify(uploadResult, null, 2) }}</pre>
        </div>
        
        <div class="upload-info">
          <p>支持格式：JPG、PNG、GIF</p>
          <p>文件大小：不超过 5MB</p>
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

const imageUrl = ref('')
const uploading = ref(false)
const uploadProgress = ref(0)
const uploadResult = ref(null)
const uploadUrl = ref('') // Element Upload 组件需要，但我们用自定义上传

const beforeUpload = (rawFile) => {
  // 检查文件类型
  const isValidType = ['image/jpeg', 'image/png', 'image/gif'].includes(rawFile.type)
  if (!isValidType) {
    ElMessage.error('只能上传 JPG、PNG、GIF 格式的图片!')
    return false
  }
  
  // 检查文件大小
  const isLt5M = rawFile.size / 1024 / 1024 < 5
  if (!isLt5M) {
    ElMessage.error('图片大小不能超过 5MB!')
    return false
  }
  
  return true
}

const handleUpload = async (options) => {
  const { file } = options
  
  uploading.value = true
  uploadProgress.value = 0
  uploadResult.value = null
  
  try {
    const response = await uploadApi.uploadImage(file, (progressEvent) => {
      if (progressEvent.total) {
        uploadProgress.value = Math.round((progressEvent.loaded / progressEvent.total) * 100)
      }
    })
    
    uploadResult.value = response.data
    imageUrl.value = response.data.url
    ElMessage.success('图片上传成功!')
    
  } catch (error) {
    console.error('上传失败:', error)
    ElMessage.error(`上传失败: ${error.message}`)
    uploadResult.value = { error: error.message }
  } finally {
    uploading.value = false
  }
}
</script>

<style scoped>
.test-upload {
  max-width: 600px;
  margin: 0 auto;
  padding: 20px;
}

.upload-section {
  text-align: center;
}

.avatar-uploader .avatar {
  width: 178px;
  height: 178px;
  display: block;
  border-radius: 6px;
  object-fit: cover;
}

.avatar-uploader-icon {
  font-size: 28px;
  color: #8c939d;
  width: 178px;
  height: 178px;
  border: 1px dashed #d9d9d9;
  border-radius: 6px;
  display: flex;
  justify-content: center;
  align-items: center;
  cursor: pointer;
  transition: border-color 0.3s;
}

.avatar-uploader-icon:hover {
  border-color: #409eff;
}

.upload-progress {
  margin: 20px 0;
  width: 300px;
  margin-left: auto;
  margin-right: auto;
}

.upload-result {
  margin: 20px 0;
  text-align: left;
  background: #f5f5f5;
  padding: 15px;
  border-radius: 4px;
}

.upload-result pre {
  margin: 0;
  white-space: pre-wrap;
  word-wrap: break-word;
}

.upload-info {
  margin-top: 20px;
  color: #909399;
  font-size: 14px;
}

.upload-info p {
  margin: 5px 0;
}
</style>