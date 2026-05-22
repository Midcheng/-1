<template>
  <div class="layout">
    <!-- Sidebar -->
    <aside class="sidebar">
      <div class="sidebar-header">
        <div class="logo-title">API测试缺陷管理系统</div>
        <div class="logo-subtitle">基于Python的微服务</div>
      </div>
      <nav class="nav-menu">
        <router-link
          v-for="item in menuItems"
          :key="item.path"
          :to="item.path"
          class="nav-item"
          :class="{ active: isActive(item.path) }"
        >
          <el-icon class="nav-icon"><component :is="item.icon" /></el-icon>
          <span>{{ item.label }}</span>
        </router-link>
      </nav>
      <div class="sidebar-collapse">
        <el-icon><DArrowLeft /></el-icon>
      </div>
    </aside>

    <!-- Main Content -->
    <div class="main-container">
      <!-- Top Header -->
      <header class="top-header">
        <div class="header-left">
          <el-icon :size="18"><Operation /></el-icon>
          <div class="breadcrumb">
            <span v-for="(item, index) in breadcrumb" :key="index">
              {{ item }}
              <span v-if="index < breadcrumb.length - 1"> / </span>
            </span>
          </div>
        </div>
        <div class="header-right">
          <div class="notification-badge">
            <el-icon :size="20"><Bell /></el-icon>
            <span class="badge">12</span>
          </div>
          <div class="user-info" @click="handleUserMenu">
            <div class="avatar">
              <el-icon><User /></el-icon>
            </div>
            <span class="role-tag">{{ userStore.roleLabel }}</span>
            <span class="username">{{ userStore.username }}</span>
            <el-icon><ArrowDown /></el-icon>
          </div>
        </div>
      </header>

      <!-- Page Content -->
      <main class="page-content">
        <router-view />
      </main>

      <!-- Footer -->
      <footer class="page-footer">
        © 2024 基于Python的微服务API测试缺陷管理系统
      </footer>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/store'
import {
  HomeFilled, Folder, Grid, Document, VideoPlay,
  MagicStick, DataLine, Setting, Bell, User,
  ArrowDown, Operation, DArrowLeft
} from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const menuItems = [
  { path: '/dashboard', label: '工作台', icon: 'HomeFilled' },
  { path: '/projects', label: '项目管理', icon: 'Folder' },
  { path: '/modules', label: '模块管理', icon: 'Grid' },
  { path: '/testcases', label: '测试用例', icon: 'Document' },
  { path: '/executions', label: '执行记录', icon: 'VideoPlay' },
  { path: '/defects', label: '缺陷管理', icon: 'MagicStick' },
  { path: '/statistics', label: '统计报表', icon: 'DataLine' },
  { path: '/settings', label: '系统设置', icon: 'Setting' }
]

const breadcrumb = computed(() => route.meta.breadcrumb || ['工作台'])

function isActive(path) {
  return route.path === path || route.path.startsWith(path + '/')
}

function handleUserMenu() {
  userStore.logout()
  router.push('/login')
}
</script>
