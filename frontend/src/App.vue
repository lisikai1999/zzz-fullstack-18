<template>
  <el-container class="app-container">
    <el-header class="app-header">
      <h1 class="app-title">自动组卷系统</h1>
      <el-menu mode="horizontal" :router="true" :default-active="route.path" class="nav-menu">
        <el-menu-item index="/questions">题库管理</el-menu-item>
        <el-menu-item index="/papers/generate">智能组卷</el-menu-item>
        <el-menu-item index="/papers">历史试卷</el-menu-item>
      </el-menu>
    </el-header>
    <el-main class="app-main">
      <router-view />
    </el-main>
  </el-container>
</template>

<script setup lang="ts">
import { useRoute } from 'vue-router'
const route = useRoute()
</script>

<style>
body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  background: #f5f7fa;
}
.app-container {
  min-height: 100vh;
}
.app-header {
  display: flex;
  align-items: center;
  background: #fff;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  padding: 0 24px;
}
.app-title {
  font-size: 18px;
  margin: 0 32px 0 0;
  color: #303133;
  white-space: nowrap;
}
.nav-menu {
  border-bottom: none;
}
.app-main {
  padding: 24px;
  max-width: 1400px;
  margin: 0 auto;
  width: 100%;
  box-sizing: border-box;
}
</style>
