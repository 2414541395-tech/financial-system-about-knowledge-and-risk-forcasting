<template>
  <div class="index-page">
    <!-- Nav Bar -->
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
      <!-- 1. 公告通知 -->
      <div class="notice-card">
        <div class="notice-bar"></div>
        <div class="notice-body">
          <div class="notice-title">📢 系统公告</div>
          <div class="notice-content">{{ homeNotice || '暂无公告' }}</div>
        </div>
      </div>

      <!-- 2. 各国风险对比 + 最新预警记录 并排 -->
      <div class="row-2col">
        <div class="section-card">
          <div class="section-title">各国风险对比</div>
          <RiskMap :countries="countries" v-if="countries.length" />
          <div v-else class="empty-center" style="height:380px">加载中...</div>
        </div>
        <div class="section-card">
          <div class="section-title">最新预警记录</div>
          <div class="alert-list" v-if="recentAlerts.length">
            <div v-for="(item, idx) in recentAlerts" :key="item.code" class="alert-item">
              <span class="alert-rank">{{ idx + 1 }}</span>
              <span class="alert-dot" :style="{ background: riskColor(item.risk_probability || 0) }"></span>
              <span class="alert-name">{{ item.name }}</span>
              <span class="alert-tag" :class="'risk-tag-' + item.risk_level">{{ riskLevelLabel(item.risk_level) }}</span>
              <span class="alert-val">{{ ((item.risk_probability || 0) * 100).toFixed(1) }}%</span>
            </div>
          </div>
          <div v-else class="empty-center" style="min-height:200px">暂无预警记录</div>
        </div>
      </div>

      <!-- 3. 世界地图 -->
      <div class="section-card">
        <div class="section-title">全球风险分布</div>
        <WorldRiskMap :countries="countries" :height="440" v-if="countries.length" />
        <div v-else class="empty-center" style="height:440px">加载中...</div>
      </div>

      <!-- 4. 历史重大危机时间轴 -->
      <div class="section-card">
        <div class="section-title">历史重大危机时间轴</div>
        <div class="crisis-timeline" v-if="crisisEvents.length">
          <div class="timeline-line"></div>
          <div class="timeline-track">
            <div v-for="event in crisisEvents" :key="event.id" class="timeline-node" @click="goToReplay(event)">
              <div class="timeline-dot" :style="{ borderColor: event.color_code || '#1a73e8' }"></div>
              <div class="timeline-year">{{ new Date(event.start_date).getFullYear() }}</div>
              <div class="timeline-label">{{ event.short_name }}</div>
            </div>
          </div>
        </div>
      </div>

      <!-- 5. 危机知识库 -->
      <div class="section-card">
        <div class="section-title-bar">
          <div class="section-title">危机知识库</div>
          <router-link to="/knowledge" class="view-more">查看更多 →</router-link>
        </div>
        <div class="card-grid">
          <div v-for="article in articles" :key="article.id" class="knowledge-card" @click="$router.push(`/knowledge/${article.id}`)">
            <div class="knowledge-cover">
              <img v-if="article.cover_image" :src="article.cover_image" alt="" />
              <div v-else class="cover-placeholder">📖</div>
            </div>
            <div class="knowledge-body">
              <div class="knowledge-type">{{ article.article_type_label }}</div>
              <h3>{{ article.title }}</h3>
              <p class="knowledge-summary">{{ article.summary }}</p>
              <div class="knowledge-meta">
                <span v-if="article.has_video" class="video-hint">▶ 视频</span>
                <span class="knowledge-views">{{ article.view_count }} 次浏览</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 6. 统计卡片（底部） -->
      <div class="stats-row">
        <div class="stat-card">
          <div class="stat-label">监测国家</div>
          <div class="stat-value">{{ stats.countries_monitored }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">高风险国家</div>
          <div class="stat-value" style="color: var(--danger-color)">{{ stats.high_risk_count }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">数据更新</div>
          <div class="stat-value">{{ stats.last_update }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">预警状态</div>
          <div class="stat-value" :style="{ color: stats.alert_count > 0 ? 'var(--danger-color)' : 'var(--success-color)' }">
            {{ stats.alert_count > 0 ? '关注' : '正常' }}
          </div>
        </div>
      </div>

    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getRiskOverview, getHomeNotice, getHomeStats } from '@/api/data'
import { getArticles } from '@/api/knowledge'
import { getReplayCrisisEvents } from '@/api/replay'
import RiskMap from '@/components/RiskMap.vue'
import WorldRiskMap from '@/components/WorldRiskMap.vue'

const router = useRouter()

const stats = ref({ countries_monitored: 10, high_risk_count: 0, last_update: '--', alert_count: 0 })
const homeNotice = ref('')
const countries = ref([])
const recentAlerts = ref([])
const crisisEvents = ref([])
const articles = ref([])

function riskColor(prob) {
  if (prob >= 0.7) return '#c62828'
  if (prob >= 0.5) return '#db4437'
  if (prob >= 0.3) return '#f4b400'
  return '#0f9d58'
}

function riskLevelLabel(level) {
  return { low: '低风险', medium: '中风险', high: '高风险', critical: '极高风险' }[level] || level
}

function goToReplay(event) {
  router.push(`/history-replay?crisis=${event.id}`)
}

onMounted(async () => {
  try {
    const [overviewRes, noticeRes, statsRes, eventsRes, articlesRes] = await Promise.all([
      getRiskOverview(), getHomeNotice(), getHomeStats(),
      getReplayCrisisEvents(), getArticles({ page: 1, page_size: 4 })
    ])
    if (overviewRes.data.code === 200) {
      const raw = overviewRes.data.data.countries || []
      countries.value = raw
      const sorted = [...raw].sort((a, b) => (b.risk_probability || 0) - (a.risk_probability || 0))
      recentAlerts.value = sorted.slice(0, 5)
      stats.value.high_risk_count = raw.filter(c => c.risk_level === 'high' || c.risk_level === 'critical').length
    }
    if (noticeRes.data.code === 200) {
      homeNotice.value = noticeRes.data.data.content || ''
    }
    if (statsRes.data.code === 200) {
      const d = statsRes.data.data
      stats.value.countries_monitored = d.country_count || countries.value.length || 10
      stats.value.alert_count = d.alert_count || 0
      const md = d.latest_market_date, ad = d.latest_alert_date
      stats.value.last_update = md && ad ? (md > ad ? md : ad) : (md || ad || '--')
    }
    if (eventsRes.data.code === 200) crisisEvents.value = eventsRes.data.data || []
    if (articlesRes.data.code === 200) articles.value = articlesRes.data.data.articles || []
  } catch (e) {
    console.error('Failed to load homepage data', e)
  }
})
</script>

<style scoped>
.index-page { background: var(--bg-color); min-height: 100vh; }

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

.page-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 24px;
}

/* ===== 公告 ===== */
.notice-card {
  display: flex;
  background: #e8f4fd;
  border-radius: var(--radius);
  margin-bottom: 24px;
  overflow: hidden;
  box-shadow: var(--shadow);
}
.notice-bar { width: 4px; background: var(--primary-color); flex-shrink: 0; }
.notice-body { padding: 14px 18px; flex: 1; }
.notice-title { font-size: 14px; font-weight: 600; color: #1a3a5c; margin-bottom: 6px; }
.notice-content { font-size: 14px; color: #3c4043; line-height: 1.6; }

/* ===== 区块卡片 ===== */
.section-card {
  background: var(--card-bg);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
  padding: 20px;
  margin-bottom: 20px;
}
.section-title {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 16px;
}
.section-title-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}
.section-title-bar .section-title { margin-bottom: 0; }
.view-more { font-size: 14px; font-weight: 400; color: var(--primary-color); }

.empty-center {
  display: flex;
  justify-content: center;
  align-items: center;
  color: var(--text-muted);
  font-size: 14px;
}

/* ===== 并排行 ===== */
.row-2col {
  display: grid;
  grid-template-columns: 1.6fr 1fr;
  gap: 20px;
  margin-bottom: 0;
}

/* ===== 预警列表 ===== */
.alert-list { display: flex; flex-direction: column; gap: 8px; }
.alert-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 0;
  border-bottom: 1px solid var(--border-color);
  font-size: 13px;
}
.alert-rank {
  width: 18px; height: 18px;
  border-radius: 50%;
  background: #e8eaed;
  color: #5f6368;
  font-size: 11px; font-weight: 600;
  display: flex; align-items: center; justify-content: center;
  flex-shrink: 0;
}
.alert-item:first-child .alert-rank { background: #db4437; color: #fff; }
.alert-item:nth-child(2) .alert-rank { background: #f4b400; color: #fff; }
.alert-item:nth-child(3) .alert-rank { background: #f4b400; color: #fff; }
.alert-dot { width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; }
.alert-name { flex: 1; font-weight: 500; font-size: 13px; }
.alert-tag {
  font-size: 11px; padding: 1px 8px; border-radius: 10px; font-weight: 500; white-space: nowrap; flex-shrink: 0;
}
.risk-tag-low { background: #e8f5e9; color: #2e7d32; }
.risk-tag-medium { background: #fff3e0; color: #e65100; }
.risk-tag-high { background: #ffebee; color: #c62828; }
.risk-tag-critical { background: #b71c1c; color: #fff; }
.alert-val {
  font-size: 13px; font-weight: 600; color: var(--text-secondary); min-width: 44px; text-align: right;
}

/* ===== 时间轴 ===== */
.crisis-timeline { position: relative; padding: 20px 0 8px; }
.timeline-line {
  position: absolute; top: 40px; left: 40px; right: 40px; height: 2px;
  background: #e8e8e8;
}
.timeline-track { display: flex; justify-content: space-between; position: relative; }
.timeline-node {
  display: flex; flex-direction: column; align-items: center; cursor: pointer; position: relative; z-index: 1;
}
.timeline-dot {
  width: 14px; height: 14px; border: 3px solid; background: #fff; border-radius: 50%;
  margin-bottom: 8px; box-shadow: 0 0 0 2px #fff;
}
.timeline-year { font-size: 15px; font-weight: 700; color: var(--text-primary); margin-bottom: 4px; }
.timeline-label { font-size: 12px; color: var(--text-secondary); text-align: center; max-width: 72px; line-height: 1.3; }

/* ===== 知识库 ===== */
.card-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 20px; }
.knowledge-card {
  background: var(--card-bg);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
  overflow: hidden;
  cursor: pointer;
  transition: var(--transition);
}
.knowledge-card:hover { transform: translateY(-4px); box-shadow: 0 4px 20px rgba(0,0,0,0.12); }
.knowledge-cover { height: 150px; background: #e8eaed; display: flex; align-items: center; justify-content: center; overflow: hidden; }
.knowledge-cover img { width: 100%; height: 100%; object-fit: cover; }
.cover-placeholder { font-size: 42px; opacity: 0.6; }
.knowledge-body { padding: 14px 16px 16px; }
.knowledge-type { font-size: 11px; color: var(--primary-color); background: #e8f0fe; padding: 1px 8px; border-radius: 4px; display: inline-block; margin-bottom: 6px; }
.knowledge-body h3 { font-size: 15px; font-weight: 600; margin-bottom: 6px; line-height: 1.4; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
.knowledge-summary { font-size: 13px; color: var(--text-secondary); line-height: 1.5; margin-bottom: 10px; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
.knowledge-meta { display: flex; justify-content: space-between; align-items: center; }
.video-hint { font-size: 12px; color: var(--primary-color); font-weight: 500; }
.knowledge-views { font-size: 12px; color: var(--text-muted); }

/* ===== 统计卡片（底部） ===== */
.stats-row {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
  margin-top: 8px;
}
.stat-card {
  background: var(--card-bg);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
  padding: 20px;
  text-align: center;
}
.stat-card .stat-label { font-size: 14px; color: var(--text-secondary); margin-bottom: 8px; }
.stat-card .stat-value { font-size: 28px; font-weight: 700; color: var(--primary-color); }

@media (max-width: 900px) {
  .row-2col { grid-template-columns: 1fr; }
  .stats-row { grid-template-columns: repeat(2, 1fr); }
}
</style>
