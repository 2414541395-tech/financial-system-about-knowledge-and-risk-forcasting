<template>
  <div class="replay-page">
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
        <h1>历史危机回放</h1>
        <p>回放重大金融危机期间的关键指标演变过程</p>
      </div>

      <div class="selector-bar">
        <span class="selector-label">选择危机事件:</span>
        <el-select v-model="selectedCrisisId" placeholder="选择危机事件" @change="loadReplay" size="large" style="width:420px">
          <el-option v-for="evt in crisisEvents" :key="evt.id" :label="evt.name" :value="evt.id" />
        </el-select>
      </div>

      <div v-if="loading" class="loading-center">
        <el-icon class="is-loading" :size="28"><Loading /></el-icon>
        <p style="margin-top:12px;color:var(--text-muted)">加载回放数据...</p>
      </div>

      <div v-else-if="replayData" class="replay-grid">
        <!-- Left: Crisis Info + Key Events -->
        <div class="chart-card info-card">
          <template v-if="replayData.crisis">
            <div class="chart-title">{{ replayData.crisis.name }}</div>
            <div class="crisis-meta">
              <p><strong>开始:</strong> {{ replayData.crisis.start_date }}</p>
              <p><strong>结束:</strong> {{ replayData.crisis.end_date }}</p>
              <p v-if="replayData.crisis.peak_date"><strong>顶峰:</strong> {{ replayData.crisis.peak_date }}</p>
              <p><strong>严重程度:</strong>
                <el-rate :model-value="replayData.crisis.severity_level" disabled show-score text-color="#ff4757" size="small" />
              </p>
            </div>
          </template>

          <div v-if="keyEvents.length" class="key-events-section">
            <div class="section-label">关键事件</div>
            <div class="key-events-list">
              <div
                v-for="(evt, i) in keyEvents"
                :key="i"
                :class="['key-event', { active: evt.date === currentDate }]"
                @click="seekToDate(evt.date)"
              >
                <div class="event-date">{{ evt.date }}</div>
                <div class="event-label">{{ evt.label }}</div>
              </div>
            </div>
          </div>

          <div v-if="currentDate" class="current-indicator">
            <p class="indicator-date">{{ currentDate }}</p>
            <p v-if="currentVix != null">VIX: <strong>{{ currentVix.toFixed(1) }}</strong></p>
            <p v-if="currentSp500 != null">S&P500: <strong>{{ currentSp500.toFixed(0) }}</strong></p>
            <p v-if="currentSpread != null">期限利差: <strong>{{ currentSpread.toFixed(2) }}%</strong></p>
          </div>
        </div>

        <!-- Charts Area -->
        <div class="charts-area">
          <div class="chart-card">
            <div class="chart-title">VIX 恐慌指数</div>
            <div ref="vixRef" style="height:310px"></div>
          </div>
          <div class="chart-card">
            <div class="chart-title">S&P 500 标普500指数</div>
            <div ref="stockRef" style="height:310px"></div>
          </div>
          <div class="chart-card" style="grid-column: 1 / -1">
            <div class="chart-title">期限利差 (10Y-2Y)</div>
            <div ref="spreadRef" style="height:310px"></div>
          </div>
        </div>
      </div>

      <div v-if="!loading && !replayData" class="empty-state">暂无回放数据</div>

      <div v-if="replayData && !loading" class="playback-bar">
        <div class="playback-controls">
          <el-button circle @click="prev" :disabled="currentIdx <= 0"><el-icon><ArrowLeft /></el-icon></el-button>
          <el-button :type="playing ? 'warning' : 'primary'" circle @click="togglePlay">
            <el-icon><VideoPause v-if="playing" /><VideoPlay v-else /></el-icon>
          </el-button>
          <el-button circle @click="next" :disabled="currentIdx >= totalLen - 1"><el-icon><ArrowRight /></el-icon></el-button>
          <span class="current-date-label">{{ currentDate || '--' }}</span>
        </div>
        <div class="playback-speed">
          <el-radio-group v-model="speed" size="small">
            <el-radio-button value="1">1x</el-radio-button>
            <el-radio-button value="2">2x</el-radio-button>
            <el-radio-button value="4">4x</el-radio-button>
          </el-radio-group>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch, nextTick } from 'vue'
import * as echarts from 'echarts'
import { getReplayCrisisEvents, getReplayData } from '@/api/replay'
import { ArrowLeft, ArrowRight, VideoPlay, VideoPause, Loading } from '@element-plus/icons-vue'
import { useRoute } from 'vue-router'

const route = useRoute()

const crisisEvents = ref([])
const selectedCrisisId = ref(null)
const replayData = ref(null)
const loading = ref(false)

const vixRef = ref(null)
const stockRef = ref(null)
const spreadRef = ref(null)

const playing = ref(false)
const speed = ref('1')
const currentIdx = ref(0)

let vixChart, stockChart, spreadChart
let timer = null

const totalLen = computed(() => replayData.value?.timeline?.dates?.length || 0)
const currentDate = computed(() => replayData.value?.timeline?.dates?.[currentIdx.value] || '')
const currentVix = computed(() => {
  const v = replayData.value?.timeline?.series?.VIX?.[currentIdx.value]
  return v != null ? v : null
})
const currentSp500 = computed(() => {
  const v = replayData.value?.timeline?.series?.SP500?.[currentIdx.value]
  return v != null ? v : null
})
const currentSpread = computed(() => {
  const v = replayData.value?.timeline?.series?.term_spread?.[currentIdx.value]
  return v != null ? v : null
})
const keyEvents = computed(() => replayData.value?.key_events || [])

// 短标签映射
function getShortLabel(dateStr) {
  const evt = keyEvents.value.find(e => e.date === dateStr)
  if (!evt) return ''
  const label = evt.label
  // 从长描述中提取简短关键词
  const shortMap = {
    '冻结': '基金冻结', '收购': '收购', '破产': '破产', '救助': '救助计划',
    '接管': '政府接管', '暴跌': '股市暴跌', '熔断': '熔断', '贬值': '货币贬值',
    '降息': '紧急降息', 'QE': '量化宽松', '减记': '债务减记',
    '泡沫': '泡沫破裂', '反垄断': '反垄断', '破产案': '破产案',
    '救助计划': '救助计划', 'IMF': 'IMF救助', '请求': '请求救助',
    '暴涨': '油价暴跌', '失业': '疫情暴发',
    '触底': '市场触底', '反弹': '开始反弹',
  }
  for (const [kw, short] of Object.entries(shortMap)) {
    if (label.includes(kw)) return short
  }
  // fallback: 取前6个字
  return label.length > 6 ? label.slice(0, 6) + '…' : label
}

onMounted(async () => {
  const res = await getReplayCrisisEvents()
  if (res.data.code === 200 && res.data.data?.length) {
    crisisEvents.value = res.data.data
    const crisisFromQuery = route.query.crisis
    const initialId = crisisFromQuery ? parseInt(crisisFromQuery) : crisisEvents.value[0].id
    selectedCrisisId.value = crisisEvents.value.some(e => e.id === initialId) ? initialId : crisisEvents.value[0].id
    await loadReplay()
  }
})

onUnmounted(() => { stopPlay() })

async function loadReplay() {
  if (!selectedCrisisId.value) return
  loading.value = true
  currentIdx.value = 0
  stopPlay()
  ;[vixChart, stockChart, spreadChart].forEach(c => { if (c) c.dispose() })
  vixChart = stockChart = spreadChart = null
  try {
    const res = await getReplayData(selectedCrisisId.value)
    if (res.data.code === 200) {
      replayData.value = res.data.data
    } else {
      replayData.value = null
    }
  } catch (e) {
    console.error(e)
    replayData.value = null
  } finally {
    loading.value = false
  }
  if (replayData.value) {
    await nextTick()
    renderAllCharts()
  }
}

function hexToRgba(hex, alpha) {
  const r = parseInt(hex.slice(1, 3), 16)
  const g = parseInt(hex.slice(3, 5), 16)
  const b = parseInt(hex.slice(5, 7), 16)
  return `rgba(${r},${g},${b},${alpha})`
}

function renderAllCharts() {
  const tl = replayData.value?.timeline
  if (!tl) return
  const dates = tl.dates || []
  const markData = makeMarkLineData()

  if (vixRef.value) {
    vixChart = echarts.init(vixRef.value)
    vixChart.setOption(makeLineOpt(dates, tl.series?.VIX || [], '#db4437', markData))
  }
  if (stockRef.value) {
    stockChart = echarts.init(stockRef.value)
    stockChart.setOption(makeLineOpt(dates, tl.series?.SP500 || [], '#1a73e8', markData))
  }
  if (spreadRef.value) {
    spreadChart = echarts.init(spreadRef.value)
    spreadChart.setOption(makeLineOpt(dates, tl.series?.term_spread || [], '#f4b400', markData))
  }
}

function makeMarkLineData() {
  const date = currentDate.value
  if (!date || !totalLen.value) return []
  const shortLabel = getShortLabel(date)
  const item = { xAxis: date }
  if (shortLabel) {
    item.label = {
      formatter: shortLabel,
      position: 'insideStartTop',
      fontSize: 11,
      fontWeight: 'bold',
      color: '#fff',
      backgroundColor: 'rgba(219,68,55,0.85)',
      padding: [2, 6],
      borderRadius: 4
    }
  }
  return [item]
}

function updateMarkLine() {
  const data = makeMarkLineData()
  ;[vixChart, stockChart, spreadChart].forEach(chart => {
    if (chart) chart.setOption({
      series: [{ markLine: { data } }]
    })
  })
}

// currentIdx 变化时更新竖线
watch(currentIdx, () => { updateMarkLine() })

function makeLineOpt(dates, data, color, markData) {
  if (!dates.length || !data.length) {
    return { title: { text: '暂无数据', left: 'center', top: 'center' } }
  }
  const areaColor = hexToRgba(color, 0.25)
  return {
    tooltip: { trigger: 'axis' },
    grid: { top: 10, left: 55, right: 20, bottom: 30 },
    xAxis: {
      type: 'category', data: dates,
      axisLabel: { rotate: 45, fontSize: 10, interval: 'auto' }
    },
    yAxis: { type: 'value' },
    series: [{
      type: 'line', data, smooth: true,
      lineStyle: { color, width: 2 },
      itemStyle: { color },
      areaStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: areaColor },
          { offset: 1, color: 'rgba(255,255,255,0.05)' }
        ])
      },
      markLine: {
        silent: true, symbol: 'none',
        lineStyle: { color: '#333', width: 2, type: 'dashed' },
        data: markData || []
      }
    }],
    dataZoom: [{ type: 'inside' }, { type: 'slider', bottom: 0, height: 14 }]
  }
}

function seekToDate(dateStr) {
  const tl = replayData.value?.timeline
  if (!tl?.dates) return
  const idx = tl.dates.indexOf(dateStr)
  if (idx >= 0) currentIdx.value = idx
}

function togglePlay() {
  if (playing.value) {
    stopPlay()
  } else {
    startPlay()
  }
}

function startPlay() {
  clearInterval(timer)
  playing.value = true
  timer = setInterval(() => {
    if (currentIdx.value < totalLen.value - 1) {
      currentIdx.value++
    } else {
      stopPlay()
    }
  }, 1500 / Number(speed.value))
}

function stopPlay() {
  playing.value = false
  clearInterval(timer)
}

function prev() { if (currentIdx.value > 0) currentIdx.value-- }
function next() { if (currentIdx.value < totalLen.value - 1) currentIdx.value++ }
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

.selector-bar {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 24px;
}
.selector-label { font-size: 15px; font-weight: 500; }

.replay-grid {
  display: grid;
  grid-template-columns: 260px 1fr;
  gap: 20px;
}
.info-card { max-height: 620px; overflow-y: auto; }
.crisis-meta { margin-bottom: 16px; }
.crisis-meta p { font-size: 13px; color: var(--text-secondary); line-height: 2; }

.key-events-section { margin-bottom: 16px; }
.section-label {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 8px;
  padding-bottom: 6px;
  border-bottom: 1px solid var(--border-color);
}
.key-events-list { display: flex; flex-direction: column; }
.key-event {
  padding: 6px 8px;
  border-left: 2px solid var(--border-color);
  margin-left: 4px;
  cursor: pointer;
  transition: var(--transition);
  border-radius: 0 4px 4px 0;
}
.key-event:hover { background: #f5f7fa; }
.key-event.active {
  border-left-color: var(--primary-color);
  background: #e8f0fe;
}
.event-date {
  font-size: 11px;
  color: var(--primary-color);
  font-weight: 600;
}
.event-label {
  font-size: 12px;
  color: var(--text-secondary);
  margin-top: 2px;
  line-height: 1.5;
}

.current-indicator {
  border-top: 1px solid var(--border-color);
  padding-top: 12px;
}
.indicator-date { font-size: 14px; font-weight: 600; color: var(--primary-color); margin-bottom: 6px; }
.current-indicator p { font-size: 13px; line-height: 2; }

.charts-area {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
}

.playback-bar {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  background: var(--card-bg);
  border-top: 1px solid var(--border-color);
  padding: 10px 24px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  box-shadow: 0 -2px 12px rgba(0,0,0,0.08);
  z-index: 100;
}
.playback-controls { display: flex; align-items: center; gap: 8px; }
.current-date-label { margin-left: 16px; font-size: 15px; font-weight: 600; color: var(--primary-color); }
</style>
