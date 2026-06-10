<template>
  <div class="knowledge-detail-page">
    <nav class="nav-bar">
      <div class="nav-inner">
        <span class="nav-brand">金融危机风险模拟系统</span>
        <div class="nav-links">
          <router-link to="/">首页</router-link>
          <router-link to="/data-browse">数据浏览</router-link>
          <router-link to="/crisis-alert">危机预警</router-link>
          <router-link to="/simulation">模拟推演</router-link>
          <router-link to="/history-replay">历史回放</router-link>
          <router-link to="/knowledge">知识库</router-link>
        </div>
      </div>
    </nav>

    <div class="page-container">
      <div class="back-link">
        <router-link to="/knowledge">← 返回知识库列表</router-link>
      </div>

      <div v-if="loading" class="loading-center">
        <el-icon class="is-loading" :size="28"><Loading /></el-icon>
        <p style="margin-top:12px;color:var(--text-muted)">加载文章...</p>
      </div>

      <div v-else-if="article" class="article-detail">
        <h1 class="article-title">{{ article.title }}</h1>
        <div class="article-meta-bar">
          <el-tag v-if="article.article_type_label">{{ article.article_type_label }}</el-tag>
          <span v-if="article.crisis_event" class="meta-text">关联事件：{{ article.crisis_event.name }}</span>
          <span class="meta-text">发布时间：{{ formatDate(article.create_time) }}</span>
          <span class="meta-text">浏览：{{ article.view_count }} 次</span>
        </div>

        <div class="article-content">
          <RichTextViewer :content="article.content" />
        </div>

        <BilibiliPlayer :bvCode="article.bv_code" />
      </div>

      <div v-else class="empty-state">文章不存在或已删除</div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { getArticleDetail } from '@/api/knowledge'
import { Loading } from '@element-plus/icons-vue'
import BilibiliPlayer from '@/components/BilibiliPlayer.vue'
import RichTextViewer from '@/components/RichTextViewer.vue'

const route = useRoute()
const article = ref(null)
const loading = ref(true)

onMounted(async () => {
  try {
    const id = route.params.id
    const res = await getArticleDetail(id)
    if (res.data.code === 200) {
      article.value = res.data.data
    }
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
})

function formatDate(dateStr) {
  if (!dateStr) return ''
  return new Date(dateStr).toLocaleDateString('zh-CN')
}
</script>

<style scoped>
.nav-bar {
  background: #fff;
  border-bottom: 1px solid var(--border-color);
  padding: 0 24px;
  position: sticky;
  top: 0;
  z-index: 50;
  box-shadow: 0 1px 4px rgba(0,0,0,0.04);
}
.nav-inner {
  max-width: 1400px;
  margin: 0 auto;
  display: flex;
  align-items: center;
  height: 52px;
}
.nav-brand {
  font-size: 16px;
  font-weight: 700;
  color: var(--primary-color);
  margin-right: 32px;
}
.nav-links { display: flex; gap: 4px; }
.nav-links a {
  padding: 6px 14px;
  border-radius: 6px;
  color: var(--text-secondary);
  font-size: 13px;
  transition: var(--transition);
}
.nav-links a:hover, .nav-links a.router-link-exact-active {
  background: #e8f0fe;
  color: var(--primary-color);
}

.back-link { margin-bottom: 24px; }
.back-link a { color: var(--text-secondary); font-size: 14px; }
.back-link a:hover { color: var(--primary-color); }

.article-detail { max-width: 900px; margin: 0 auto; }
.article-title { font-size: 28px; font-weight: 700; line-height: 1.4; margin-bottom: 16px; }
.article-meta-bar {
  display: flex;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap;
  margin-bottom: 32px;
  padding-bottom: 20px;
  border-bottom: 1px solid var(--border-color);
}
.meta-text { font-size: 13px; color: var(--text-secondary); }

.article-content {
  background: var(--card-bg);
  border-radius: var(--radius);
  padding: 40px;
  box-shadow: var(--shadow);
  line-height: 1.9;
  font-size: 15px;
}
</style>
