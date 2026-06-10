<template>
  <div class="admin-login-page">
    <div class="login-card">
      <h2>管理端登录</h2>
      <p class="login-subtitle">请输入管理口令</p>
      <el-input
        v-model="password"
        type="password"
        placeholder="请输入口令"
        prefix-icon="Lock"
        show-password
        @keyup.enter="handleLogin"
        size="large"
      />
      <el-button type="primary" size="large" :loading="loading" @click="handleLogin" class="login-btn">
        登录
      </el-button>
      <p class="login-hint">默认口令：admin123</p>
      <p v-if="errorMsg" class="login-error">{{ errorMsg }}</p>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { adminLogin } from '@/api/admin'
import { ElMessage } from 'element-plus'

const router = useRouter()
const route = useRoute()

const password = ref('')
const loading = ref(false)
const errorMsg = ref('')

async function handleLogin() {
  if (!password.value) {
    errorMsg.value = '请输入口令'
    return
  }
  loading.value = true
  errorMsg.value = ''
  try {
    const res = await adminLogin(password.value)
    if (res.data.code === 200) {
      sessionStorage.setItem('admin_token', res.data.data.token)
      ElMessage.success('登录成功')
      const redirect = route.query.redirect || '/admin/layout'
      router.push(redirect)
    } else {
      errorMsg.value = res.data.msg || '密码错误'
    }
  } catch (e) {
    errorMsg.value = '登录失败，请检查网络连接'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.admin-login-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #0d1b3e 0%, #1a73e8 100%);
}

.login-card {
  background: #fff;
  border-radius: 12px;
  padding: 48px 40px;
  width: 400px;
  text-align: center;
  box-shadow: 0 20px 60px rgba(0,0,0,0.3);
}

.login-card h2 {
  font-size: 24px;
  color: var(--text-primary);
  margin-bottom: 8px;
}

.login-subtitle {
  color: var(--text-secondary);
  margin-bottom: 32px;
}

.login-btn {
  width: 100%;
  margin-top: 24px;
}

.login-hint {
  margin-top: 16px;
  font-size: 12px;
  color: var(--text-muted);
}

.login-error {
  margin-top: 12px;
  color: var(--danger-color);
  font-size: 13px;
}
</style>
