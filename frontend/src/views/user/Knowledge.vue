<template>
  <div class="knowledge-page">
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
      <div class="page-header">
        <h1>危机知识库</h1>
        <p>深入了解历史上重大金融危机的成因、应对与影响</p>
      </div>

      <div class="filter-bar">
        <div class="type-tabs">
          <span :class="['type-tab', { active: activeType === '' }]" @click="activeType = ''; fetchArticles()">全部</span>
          <span v-for="t in articleTypes" :key="t.key" :class="['type-tab', { active: activeType === t.key }]" @click="activeType = t.key; fetchArticles()">{{ t.label }}</span>
        </div>
        <div class="search-box">
          <el-input v-model="searchKeyword" placeholder="搜索文章标题..." clearable @clear="fetchArticles" @keyup.enter="fetchArticles">
            <template #prefix><el-icon><Search /></el-icon></template>
          </el-input>
        </div>
      </div>

      <div v-if="loading" class="loading-center"><el-icon class="is-loading" :size="28"><Loading /></el-icon></div>

      <div v-else-if="articles.length" class="card-grid articles-grid">
        <div v-for="article in articles" :key="article.id" class="article-card" @click="$router.push(`/knowledge/${article.id}`)">
          <div class="article-cover">
            <img v-if="article.cover_image" :src="article.cover_image" alt="" />
            <div v-else class="cover-placeholder">📚</div>
            <span v-if="article.has_video" class="video-badge">▶ 视频</span>
          </div>
          <div class="article-body">
            <h3>{{ article.title }}</h3>
            <p class="article-summary">{{ article.summary }}</p>
            <div class="article-meta">
              <el-tag v-if="article.crisis_event" size="small" effect="plain">{{ article.crisis_event.name }}</el-tag>
              <span class="meta-item">{{ article.article_type_label }}</span>
              <span class="meta-item">{{ article.view_count }} 次浏览</span>
              <span class="meta-item">{{ formatDate(article.create_time) }}</span>
            </div>
          </div>
        </div>
      </div>

      <div v-else class="empty-state">暂无符合条件的文章</div>

      <el-pagination v-if="total > pageSize" v-model:current-page="currentPage" :page-size="pageSize" :total="total" layout="prev, pager, next" @current-change="fetchArticles" style="margin-top:24px" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getArticles } from '@/api/knowledge'
import { Search, Loading } from '@element-plus/icons-vue'

const articleTypes = [
  { key: 'cause', label: '成因分析' },
  { key: 'response', label: '应对措施' },
  { key: 'case_study', label: '案例研究' },
  { key: 'timeline', label: '时间线梳理' },
  { key: 'lesson', label: '经验教训' }
]

const articles = ref([])
const activeType = ref('')
const searchKeyword = ref('')
const currentPage = ref(1)
const pageSize = ref(9)
const total = ref(0)
const loading = ref(false)

onMounted(() => fetchArticles())

async function fetchArticles() {
  loading.value = true
  try {
    const params = { page: currentPage.value, page_size: pageSize.value }
    if (activeType.value) params.type = activeType.value
    if (searchKeyword.value) params.search = searchKeyword.value

    const res = await getArticles(params)
    if (res.data.code === 200) {
      articles.value = res.data.data.articles || []
      total.value = res.data.data.total || 0
    }
  } finally {
    loading.value = false
  }
}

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

.filter-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  flex-wrap: wrap;
  gap: 16px;
}
.type-tabs { display: flex; }
.type-tab {
  padding: 8px 18px;
  border: 1px solid var(--border-color);
  cursor: pointer;
  font-size: 13px;
  color: var(--text-secondary);
  background: #fff;
  transition: var(--transition);
}
.type-tab:first-child { border-radius: 6px 0 0 6px; }
.type-tab:last-child { border-radius: 0 6px 6px 0; }
.type-tab.active { background: var(--primary-color); color: #fff; border-color: var(--primary-color); }
.search-box { width: 260px; }
.articles-grid { grid-template-columns: repeat(3, 1fr); }

.article-card {
  background: var(--card-bg);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
  overflow: hidden;
  cursor: pointer;
  transition: var(--transition);
}
.article-card:hover { transform: translateY(-4px); box-shadow: 0 6px 24px rgba(0,0,0,0.12); }
.article-cover {
  height: 180px;
  background: #e8eaed;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  overflow: hidden;
}
.article-cover img { width: 100%; height: 100%; object-fit: cover; }
.cover-placeholder { font-size: 48px; }
.video-badge {
  position: absolute;
  bottom: 8px;
  right: 8px;
  background: rgba(0,0,0,0.65);
  color: #fff;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 12px;
}
.article-body { padding: 16px; }
.article-body h3 {
  font-size: 15px;
  font-weight: 600;
  margin-bottom: 8px;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
.article-summary {
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.6;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  margin-bottom: 12px;
}
.article-meta { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.meta-item { font-size: 12px; color: var(--text-muted); }

@media (max-width: 900px) {
  .articles-grid { grid-template-columns: 1fr; }
}
</style>
