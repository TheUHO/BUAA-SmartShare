import { createApp } from 'vue'
import { createPinia } from 'pinia'
import piniaPluginPersistedstate from 'pinia-plugin-persistedstate'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import zhCn from 'element-plus/dist/locale/zh-cn.mjs'

import App from './App.vue'
import router from './router'

console.log('main.js 开始执行')

// 隐藏加载动画
const loading = document.getElementById('loading')
if (loading) {
  loading.style.display = 'none'
  console.log('隐藏加载动画')
}

const app = createApp(App)
console.log('Vue app 创建成功')

// Pinia 状态管理
const pinia = createPinia()
pinia.use(piniaPluginPersistedstate)
app.use(pinia)
console.log('Pinia 状态管理配置成功')

// Vue Router
app.use(router)
console.log('路由配置成功')

// Element Plus
app.use(ElementPlus, {
  locale: zhCn,
})
console.log('Element Plus 配置成功')

app.mount('#app')
console.log('Vue app 挂载成功')