<template>
  <div class="admin-layout">
    <!-- Sidebar -->
    <aside class="admin-sidebar">
      <div class="sidebar-header">
        <h2>危机模拟 · 管理端</h2>
      </div>
      <nav class="sidebar-nav">
        <router-link
          v-for="item in menuItems"
          :key="item.path"
          :to="`/admin/layout/${item.path}`"
          class="nav-item"
          active-class="nav-active"
        >
          <span class="nav-icon">{{ item.icon }}</span>
          <span>{{ item.label }}</span>
        </router-link>
      </nav>
    </aside>

    <!-- Main -->
    <div class="admin-main">
      <header class="admin-header">
        <span class="header-title">金融危机风险模拟系统</span>
        <el-button size="small" @click="handleLogout">退出登录</el-button>
      </header>
      <div class="admin-content">
        <router-view />
      </div>
    </div>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'

const router = useRouter()

const menuItems = [
  { path: 'dashboard', label: '数据统计', icon: '📊' },
  { path: 'datasource', label: '数据源管理', icon: '📥' },
  { path: 'knowledge', label: '知识库管理', icon: '📝' },
  { path: 'model', label: '模型管理', icon: '🧠' },
  { path: 'config', label: '系统配置', icon: '⚙️' }
]

function handleLogout() {
  sessionStorage.removeItem('admin_token')
  router.push('/admin')
}
</script>

<style scoped>
.admin-layout {
  display: flex;
  min-height: 100vh;
}

.admin-sidebar {
  width: var(--sidebar-width);
  background: linear-gradient(180deg, #0d1b3e 0%, #162e5c 100%);
  color: #fff;
  display: flex;
  flex-direction: column;
  position: fixed;
  top: 0;
  left: 0;
  bottom: 0;
  z-index: 10;
}

.sidebar-header {
  padding: 24px 20px;
  border-bottom: 1px solid rgba(255,255,255,0.1);
}

.sidebar-header h2 {
  font-size: 16px;
  font-weight: 600;
  color: #fff;
}

.sidebar-nav {
  flex: 1;
  padding: 12px 0;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 24px;
  color: rgba(255,255,255,0.7);
  transition: all 0.2s;
  font-size: 14px;
}

.nav-item:hover {
  background: rgba(255,255,255,0.08);
  color: #fff;
}

.nav-active {
  background: rgba(255,255,255,0.12);
  color: #fff;
  border-right: 3px solid var(--primary-color);
}

.nav-icon { font-size: 18px; }

.admin-main {
  flex: 1;
  margin-left: var(--sidebar-width);
  display: flex;
  flex-direction: column;
}

.admin-header {
  height: var(--header-height);
  background: var(--card-bg);
  border-bottom: 1px solid var(--border-color);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  position: sticky;
  top: 0;
  z-index: 5;
}

.header-title { font-size: 15px; font-weight: 600; }

.admin-content {
  flex: 1;
  padding: 24px;
}
</style>
