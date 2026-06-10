<template>
  <div>
    <h2 class="admin-page-title">系统配置</h2>

    <!-- 首页公告 - 独立编辑区 -->
    <div class="notice-section">
      <div class="notice-section-title">
        <span class="notice-icon">📢</span>
        首页公告编辑
        <span class="notice-hint">修改后首页即时生效</span>
      </div>
      <div class="notice-preview-card">
        <div class="preview-label">前台展示效果</div>
        <div class="preview-content">
          <div class="preview-bar"></div>
          <div class="preview-body">
            <div class="preview-title">📢 系统公告</div>
            <div class="preview-text">{{ noticeText || '暂无公告' }}</div>
          </div>
        </div>
      </div>
      <div class="notice-editor">
        <el-input
          v-model="noticeText"
          type="textarea"
          :rows="5"
          placeholder="请输入首页公告内容，留空则显示'暂无公告'"
          maxlength="500"
          show-word-limit
          resize="vertical"
        />
        <div class="notice-actions">
          <span class="notice-tip">💡 保存后刷新首页即可看到更新</span>
          <el-button type="primary" :loading="noticeSaving" @click="handleSaveNotice">
            {{ noticeSaving ? '保存中...' : '保存公告' }}
          </el-button>
        </div>
      </div>
    </div>

    <!-- 其他配置 -->
    <div class="config-form">
      <div class="config-form-header">其他配置项</div>
      <el-form label-width="140px" label-position="right">
        <el-form-item v-for="item in otherConfigs" :key="item.config_key" :label="item.description || item.config_key">
          <el-input
            v-if="item.config_key === 'admin_password'"
            v-model="item.config_value"
            type="password"
            show-password
          />
          <el-input
            v-else-if="item.config_key === 'home_banner'"
            v-model="item.config_value"
            type="textarea"
            :rows="3"
          />
          <el-input
            v-else-if="item.config_key === 'site_description'"
            v-model="item.config_value"
            type="textarea"
            :rows="2"
          />
          <el-input
            v-else
            v-model="item.config_value"
          />
        </el-form-item>

        <el-form-item>
          <el-button type="primary" :loading="saving" @click="handleSaveAll">
            保存所有配置
          </el-button>
        </el-form-item>
      </el-form>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { getSystemConfigs, updateSystemConfig } from '@/api/admin'
import { ElMessage } from 'element-plus'

const configs = ref([])
const saving = ref(false)
const noticeSaving = ref(false)
const noticeText = ref('')

const defaultConfigs = [
  { config_key: 'admin_password', config_value: 'admin123', description: '管理端登录口令' },
  { config_key: 'site_title', config_value: '金融危机风险模拟系统', description: '网站标题' },
  { config_key: 'site_description', config_value: '基于机器学习的金融危机预警与模拟平台', description: '网站描述' },
  { config_key: 'home_notice', config_value: '欢迎使用金融危机风险模拟系统，数据已更新至最新。', description: '首页公告' },
  { config_key: 'alert_threshold_high', config_value: '0.7', description: '高风险阈值' },
  { config_key: 'alert_threshold_medium', config_value: '0.4', description: '中风险阈值' },
  { config_key: 'data_update_interval', config_value: '24', description: '数据更新间隔（小时）' },
  { config_key: 'home_banner', config_value: '[]', description: '首页轮播图JSON' }
]

// 其他配置项（排除 home_notice）
const otherConfigs = computed(() =>
  configs.value.filter(item => item.config_key !== 'home_notice')
)

onMounted(async () => {
  try {
    const res = await getSystemConfigs()
    if (res.data.code === 200) {
      configs.value = res.data.data || defaultConfigs
    } else {
      configs.value = defaultConfigs
    }
  } catch {
    configs.value = defaultConfigs
  }
  // 从 configs 中提取 home_notice
  const notice = configs.value.find(item => item.config_key === 'home_notice')
  noticeText.value = notice ? notice.config_value : ''
})

async function handleSaveNotice() {
  noticeSaving.value = true
  try {
    await updateSystemConfig('home_notice', noticeText.value)
    // 同步到 configs 列表，保持数据一致
    const notice = configs.value.find(item => item.config_key === 'home_notice')
    if (notice) notice.config_value = noticeText.value
    ElMessage.success('首页公告已保存，刷新首页即可生效')
  } catch (e) {
    ElMessage.error('保存失败')
  } finally {
    noticeSaving.value = false
  }
}

async function handleSaveAll() {
  saving.value = true
  try {
    for (const item of configs.value) {
      await updateSystemConfig(item.config_key, item.config_value)
    }
    ElMessage.success('所有配置保存成功')
  } catch (e) {
    ElMessage.error('保存失败')
  } finally {
    saving.value = false
  }
}
</script>

<style scoped>
.admin-page-title {
  font-size: 20px;
  font-weight: 600;
  margin-bottom: 24px;
  color: #202124;
}

/* ===== 首页公告编辑区 ===== */
.notice-section {
  background: #fff;
  border: 1px solid #e4e7ed;
  border-radius: 10px;
  padding: 28px 32px;
  margin-bottom: 28px;
  max-width: 800px;
  box-shadow: 0 1px 4px rgba(0,0,0,0.04);
}
.notice-section-title {
  font-size: 16px;
  font-weight: 600;
  color: #202124;
  margin-bottom: 20px;
  display: flex;
  align-items: center;
  gap: 8px;
}
.notice-icon {
  font-size: 18px;
}
.notice-hint {
  font-size: 12px;
  font-weight: 400;
  color: #0f9d58;
  background: #e6f4ea;
  padding: 2px 10px;
  border-radius: 10px;
  margin-left: 4px;
}

/* 预览卡片 */
.notice-preview-card {
  margin-bottom: 20px;
}
.preview-label {
  font-size: 12px;
  color: #5f6368;
  margin-bottom: 8px;
  font-weight: 500;
}
.preview-content {
  display: flex;
  background: #e8f4fd;
  border-radius: 8px;
  overflow: hidden;
}
.preview-bar {
  width: 4px;
  background: #1a73e8;
  flex-shrink: 0;
}
.preview-body {
  padding: 12px 16px;
  flex: 1;
}
.preview-title {
  font-size: 14px;
  font-weight: 600;
  color: #1a3a5c;
  margin-bottom: 6px;
}
.preview-text {
  font-size: 13px;
  color: #3c4043;
  line-height: 1.5;
}

/* 编辑器 */
.notice-editor {
  /* 编辑器区域 */
}
.notice-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 12px;
}
.notice-tip {
  font-size: 13px;
  color: #9aa0a6;
}

/* ===== 其他配置 ===== */
.config-form {
  background: #fff;
  border: 1px solid #e4e7ed;
  border-radius: 10px;
  padding: 28px 32px;
  max-width: 800px;
  box-shadow: 0 1px 4px rgba(0,0,0,0.04);
}
.config-form-header {
  font-size: 15px;
  font-weight: 600;
  color: #202124;
  margin-bottom: 20px;
  padding-bottom: 12px;
  border-bottom: 1px solid #e4e7ed;
}
</style>
