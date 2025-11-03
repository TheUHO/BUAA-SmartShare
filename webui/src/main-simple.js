import { createApp } from 'vue'
import App from './App.vue'

console.log('main.js 开始执行')

const app = createApp(App)
console.log('Vue app 创建成功')

app.mount('#app')
console.log('Vue app 挂载成功')