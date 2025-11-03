<template>
  <div id="app">
    <h1>测试页面</h1>
    <p>如果你能看到这个，说明Vue基础运行正常</p>
    <router-view />
  </div>
</template>

<script setup>
console.log('App.vue 组件已加载')
</script>

<style>
body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', sans-serif;
}

#app {
  padding: 20px;
}
</style>