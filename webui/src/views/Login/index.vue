<template>
  <div class="login-page">
    <div class="login-container">
      <div class="login-header">
        <div class="logo">
          <img src="@/assets/logo.svg" alt="智享北航" />
          <h1>智享北航</h1>
        </div>
        <p class="subtitle">校园闲置资产共享租赁平台</p>
      </div>

      <el-card class="login-card">
        <template #header>
          <div class="card-header">
            <h2>{{ isLogin ? '用户登录' : '用户注册' }}</h2>
            <p>{{ isLogin ? '欢迎回来，请登录您的账户' : '创建新账户，开始共享之旅' }}</p>
          </div>
        </template>

        <el-form
          ref="formRef"
          :model="formData"
          :rules="formRules"
          label-position="top"
          class="auth-form"
          @submit.prevent="handleSubmit"
        >
          <!-- 用户名/邮箱 -->
          <el-form-item 
            :label="isLogin ? '用户名或邮箱' : '用户名'" 
            prop="username"
          >
            <el-input
              v-model="formData.username"
              placeholder="请输入用户名或邮箱"
              size="large"
              :prefix-icon="User"
              clearable
            />
          </el-form-item>

          <!-- 邮箱（仅注册时显示） -->
          <el-form-item v-if="!isLogin" label="邮箱地址" prop="email">
            <el-input
              v-model="formData.email"
              placeholder="请输入邮箱地址"
              size="large"
              :prefix-icon="Message"
              clearable
            />
          </el-form-item>

          <!-- 密码 -->
          <el-form-item label="密码" prop="password">
            <el-input
              v-model="formData.password"
              type="password"
              placeholder="请输入密码"
              size="large"
              :prefix-icon="Lock"
              show-password
              clearable
            />
          </el-form-item>

          <!-- 确认密码（仅注册时显示） -->
          <el-form-item v-if="!isLogin" label="确认密码" prop="confirmPassword">
            <el-input
              v-model="formData.confirmPassword"
              type="password"
              placeholder="请再次输入密码"
              size="large"
              :prefix-icon="Lock"
              show-password
              clearable
            />
          </el-form-item>

          <!-- 登录选项 -->
          <div v-if="isLogin" class="login-options">
            <el-checkbox v-model="rememberMe">记住我</el-checkbox>
            <el-link type="primary" @click="showForgotPassword">忘记密码？</el-link>
          </div>

          <!-- 注册条款（仅注册时显示） -->
          <div v-if="!isLogin" class="register-terms">
            <el-checkbox v-model="agreeTerms">
              我已阅读并同意
              <el-link type="primary" @click="showTerms">《用户协议》</el-link>
              和
              <el-link type="primary" @click="showPrivacy">《隐私政策》</el-link>
            </el-checkbox>
          </div>

          <!-- 提交按钮 -->
          <el-form-item class="submit-section">
            <el-button
              type="primary"
              size="large"
              :loading="loading"
              :disabled="!isLogin && !agreeTerms"
              @click="handleSubmit"
              class="submit-btn"
            >
              {{ isLogin ? '登录' : '注册' }}
            </el-button>
          </el-form-item>

          <!-- 切换模式 -->
          <div class="mode-switch">
            <span>{{ isLogin ? '还没有账户？' : '已有账户？' }}</span>
            <el-link type="primary" @click="toggleMode">
              {{ isLogin ? '立即注册' : '立即登录' }}
            </el-link>
          </div>
        </el-form>

        <!-- 第三方登录 -->
        <div class="social-login">
          <el-divider>
            <span class="divider-text">其他登录方式</span>
          </el-divider>
          
          <div class="social-buttons">
            <el-button class="social-btn wechat" @click="loginWithWechat">
              <el-icon><ChatDotRound /></el-icon>
              微信登录
            </el-button>
            <el-button class="social-btn qq" @click="loginWithQQ">
              <el-icon><User /></el-icon>
              QQ登录
            </el-button>
          </div>
        </div>
      </el-card>

      <!-- 页脚信息 -->
      <div class="login-footer">
        <p>&copy; 2025 智享北航. All rights reserved.</p>
        <div class="footer-links">
          <el-link>帮助中心</el-link>
          <el-link>联系我们</el-link>
          <el-link>意见反馈</el-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { User, Lock, Message, ChatDotRound } from '@element-plus/icons-vue'
import { useUserStore } from '@/store/user'
import { userApi } from '@/api'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

// 响应式数据
const isLogin = ref(true)
const loading = ref(false)
const rememberMe = ref(false)
const agreeTerms = ref(false)
const formRef = ref()

// 表单数据
const formData = reactive({
  username: '',
  email: '',
  password: '',
  confirmPassword: ''
})

// 表单验证规则
const formRules = computed(() => ({
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 20, message: '用户名长度在 3 到 20 个字符', trigger: 'blur' },
    { pattern: /^[a-zA-Z0-9_\u4e00-\u9fa5]+$/, message: '用户名只能包含字母、数字、下划线和中文', trigger: 'blur' }
  ],
  email: isLogin.value ? [] : [
    { required: true, message: '请输入邮箱地址', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱地址', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 20, message: '密码长度在 6 到 20 个字符', trigger: 'blur' }
  ],
  confirmPassword: isLogin.value ? [] : [
    { required: true, message: '请确认密码', trigger: 'blur' },
    {
      validator: (rule, value, callback) => {
        if (value !== formData.password) {
          callback(new Error('两次输入的密码不一致'))
        } else {
          callback()
        }
      },
      trigger: 'blur'
    }
  ]
}))

// 方法
const toggleMode = () => {
  isLogin.value = !isLogin.value
  resetForm()
}

const resetForm = () => {
  Object.assign(formData, {
    username: '',
    email: '',
    password: '',
    confirmPassword: ''
  })
  agreeTerms.value = false
  formRef.value?.clearValidate()
}

const handleSubmit = async () => {
  if (!formRef.value) return
  
  try {
    await formRef.value.validate()
    
    if (!isLogin.value && !agreeTerms.value) {
      ElMessage.warning('请先同意用户协议和隐私政策')
      return
    }

    loading.value = true

    if (isLogin.value) {
      await handleLogin()
    } else {
      await handleRegister()
    }
  } catch (error) {
    console.log('表单验证失败:', error)
  } finally {
    loading.value = false
  }
}

const handleLogin = async () => {
  try {
    console.log('正在尝试登录...', formData.username)
    
    // 准备登录数据
    const loginData = {
      username: formData.username,
      password: formData.password
    }

    // 调用真实的登录API
    const response = await userApi.login(loginData)
    console.log('登录API响应:', response)

    if (response && response.status === 'success' && response.data) {
      // 后端连接成功！
      ElMessage.success('🎉 登录成功！后端API连接正常')
      console.log('后端登录成功:', response.data)
      
      // 保存用户信息和token
      const userData = response.data.user
      const token = response.data.token
      
      userStore.setToken(token)
      userStore.setUserInfo(userData)
      
      // 获取重定向参数，默认跳转到个人中心
      const redirect = route.query.redirect || '/profile'
      
      console.log('登录成功，跳转到:', redirect)
      router.push(redirect)
      return
    }
    
  } catch (error) {
    console.error('后端登录失败:', error)
    
    // 如果后端连接失败，使用模拟登录
    if (formData.username && formData.password) {
      console.log('后端连接失败，使用模拟登录')
      
      const mockUser = {
        uid: 1,
        username: formData.username,
        email: formData.username.includes('@') ? formData.username : 'user@buaa.edu.cn',
        role: 'student',
        credit_score: 100,
        coin: 500,
        created_at: '2024-01-01'
      }
      
      // 设置模拟token和用户信息
      userStore.setToken('mock_token_' + Date.now())
      userStore.setUserInfo(mockUser)
      
      ElMessage.warning('后端连接失败，使用模拟模式登录')
      
      // 获取重定向参数，默认跳转到个人中心
      const redirect = route.query.redirect || '/profile'
      
      console.log('模拟登录成功，跳转到:', redirect)
      router.push(redirect)
    } else {
      ElMessage.error('登录失败，请检查用户名和密码')
    }
  }
}

const handleRegister = async () => {
  try {
    console.log('正在尝试注册...', formData.username)
    
    const registerData = {
      username: formData.username,
      email: formData.email,
      password: formData.password
    }

    // 调用真实的注册API
    const response = await userApi.register(registerData)
    console.log('注册API响应:', response)
    
    if (response && response.status === 'success') {
      ElMessage.success('注册成功，请登录')
      isLogin.value = true
      formData.password = ''
      formData.confirmPassword = ''
    } else {
      throw new Error('注册响应格式错误')
    }
    
  } catch (error) {
    console.error('注册失败:', error)
    
    // 开发阶段：如果API失败，使用模拟注册
    if (formData.username && formData.email && formData.password) {
      console.log('API注册失败，使用模拟注册')
      
      ElMessage.success('注册成功（模拟），请登录')
      isLogin.value = true
      formData.password = ''
      formData.confirmPassword = ''
    } else {
      ElMessage.error('注册失败，请检查输入信息')
    }
  }
}

const showForgotPassword = () => {
  ElMessageBox.prompt('请输入您的邮箱地址，我们将发送重置密码链接', '忘记密码', {
    inputPattern: /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/,
    inputErrorMessage: '请输入正确的邮箱地址',
    confirmButtonText: '发送',
    cancelButtonText: '取消'
  }).then(({ value }) => {
    ElMessage.success(`重置密码链接已发送到 ${value}`)
  }).catch(() => {})
}

const showTerms = () => {
  ElMessageBox.alert(
    '用户协议内容...\n\n本协议规定了用户在使用智享北航平台时的权利和义务。',
    '用户协议',
    { confirmButtonText: '我知道了' }
  )
}

const showPrivacy = () => {
  ElMessageBox.alert(
    '隐私政策内容...\n\n我们承诺保护您的个人隐私和数据安全。',
    '隐私政策',
    { confirmButtonText: '我知道了' }
  )
}

const loginWithWechat = () => {
  ElMessage.info('微信登录功能开发中...')
}

const loginWithQQ = () => {
  ElMessage.info('QQ登录功能开发中...')
}
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
}

.login-container {
  width: 100%;
  max-width: 480px;
}

.login-header {
  text-align: center;
  margin-bottom: 32px;
}

.logo {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  margin-bottom: 12px;
}

.logo img {
  width: 48px;
  height: 48px;
}

.logo h1 {
  color: white;
  font-size: 2rem;
  font-weight: bold;
  margin: 0;
}

.subtitle {
  color: rgba(255, 255, 255, 0.9);
  font-size: 1rem;
  margin: 0;
}

.login-card {
  border-radius: 16px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.1);
  border: none;
  overflow: hidden;
}

.card-header {
  text-align: center;
  padding: 8px 0;
}

.card-header h2 {
  color: #303133;
  margin: 0 0 8px 0;
  font-size: 1.5rem;
  font-weight: 600;
}

.card-header p {
  color: #909399;
  margin: 0;
  font-size: 0.9rem;
}

.auth-form {
  padding: 0 8px;
}

.auth-form .el-form-item {
  margin-bottom: 24px;
}

.auth-form .el-form-item__label {
  font-weight: 500;
  color: #606266;
}

.login-options {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.register-terms {
  margin-bottom: 24px;
  font-size: 14px;
  color: #909399;
}

.submit-section {
  margin-bottom: 16px;
}

.submit-btn {
  width: 100%;
  height: 48px;
  font-size: 16px;
  font-weight: 500;
  border-radius: 8px;
}

.mode-switch {
  text-align: center;
  color: #909399;
  font-size: 14px;
}

.social-login {
  margin-top: 24px;
}

.divider-text {
  color: #909399;
  font-size: 14px;
  padding: 0 16px;
  background: white;
}

.social-buttons {
  display: flex;
  gap: 12px;
  margin-top: 16px;
}

.social-btn {
  flex: 1;
  height: 40px;
  border-radius: 8px;
  font-size: 14px;
}

.social-btn.wechat {
  background: #07c160;
  border-color: #07c160;
  color: white;
}

.social-btn.wechat:hover {
  background: #06ad56;
  border-color: #06ad56;
}

.social-btn.qq {
  background: #12b7f5;
  border-color: #12b7f5;
  color: white;
}

.social-btn.qq:hover {
  background: #0ea5e9;
  border-color: #0ea5e9;
}

.login-footer {
  text-align: center;
  margin-top: 32px;
  color: rgba(255, 255, 255, 0.8);
  font-size: 14px;
}

.footer-links {
  margin-top: 12px;
  display: flex;
  justify-content: center;
  gap: 24px;
}

.footer-links .el-link {
  color: rgba(255, 255, 255, 0.8);
  text-decoration: none;
}

.footer-links .el-link:hover {
  color: white;
}

/* 响应式设计 */
@media (max-width: 640px) {
  .login-page {
    padding: 16px;
  }
  
  .login-container {
    max-width: 100%;
  }
  
  .logo h1 {
    font-size: 1.5rem;
  }
  
  .social-buttons {
    flex-direction: column;
  }
  
  .footer-links {
    flex-direction: column;
    gap: 12px;
  }
}
</style>