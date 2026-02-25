<template>
  <div class="app-container">
    <el-container>
      <el-header>
        <h1>Redfish 服务器管理工具</h1>
      </el-header>
      <el-container>
        <el-aside width="200px">
          <el-menu
            :default-active="$route.path"
            router
          >
            <el-menu-item index="/single">
              <el-icon><Search /></el-icon>
              <span>单次查询</span>
            </el-menu-item>
            <el-menu-item index="/batch">
              <el-icon><List /></el-icon>
              <span>批量查询</span>
            </el-menu-item>
            <el-menu-item index="/export">
              <el-icon><Download /></el-icon>
              <span>脚本导出</span>
            </el-menu-item>
          </el-menu>
        </el-aside>
        <el-main>
          <router-view />
        </el-main>
      </el-container>
    </el-container>
  </div>
</template>

<script setup>
import { Search, List, Download } from '@element-plus/icons-vue'
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

html, body, #app {
  height: 100%;
}

.app-container {
  height: 100%;
}

.el-container {
  height: 100%;
}

.el-header {
  background-color: #409EFF;
  color: white;
  display: flex;
  align-items: center;
}

.el-header h1 {
  font-size: 20px;
  font-weight: normal;
}

.el-aside {
  background-color: #f5f7fa;
}

.el-menu {
  border-right: none;
}

.el-main {
  background-color: #fff;
  padding: 20px;
}
</style>
