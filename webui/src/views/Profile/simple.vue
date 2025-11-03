<template>
  <div class="profile-page">
    <h1>个人中心测试页面</h1>
    <p>如果你能看到这个内容，说明页面渲染正常</p>
    
    <div class="debug-info">
      <h3>调试信息</h3>
      <p>页面加载时间: {{ new Date().toLocaleString() }}</p>
    </div>
  </div>
</template>

<script setup>
import { onMounted } from 'vue'

onMounted(() => {
  console.log('简化版个人中心页面已加载')
})
</script>

<style scoped>
.profile-page {
  padding: 20px;
  background: #f5f7fa;
  min-height: calc(100vh - 60px);
}

.debug-info {
  background: #e8f4fd;
  padding: 20px;
  border-radius: 8px;
  margin-top: 20px;
}
</style>