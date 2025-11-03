<template>
  <div class="register-redirect">
    <el-result
      icon="info"
      title="注册功能已集成"
      sub-title="注册功能已集成到登录页面，请前往登录页面进行注册"
    >
      <template #extra>
        <el-button type="primary" @click="$router.push('/login')">
          前往登录页面
        </el-button>
      </template>
    </el-result>
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()

onMounted(() => {
  // 自动跳转到登录页面
  setTimeout(() => {
    router.push('/login')
  }, 2000)
})
</script>

<style scoped>
.register-redirect {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 60vh;
}
</style>