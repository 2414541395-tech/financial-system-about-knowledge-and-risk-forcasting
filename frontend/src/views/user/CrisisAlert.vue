<template>
  <div class="alert-page">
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
        <h1>危机预警仪表盘</h1>
        <p>基于机器学习模型的全球金融危机风险预警</p>
      </div>

      <div class="alert-layout">
        <!-- Left: Country Panel -->
        <div class="country-panel">
          <h3>选择国家</h3>
          <div class="country-list">
            <div v-for="c in countries" :key="c.id"
              :class="['country-card', { active: selectedCountry?.id === c.id }]"
              @click="selectCountry(c)">
            <span class="country-name">{{ c.name }}</span>
              <el-tag v-if="c.risk_level" :type="riskTagType(c.risk_level)" size="small" effect="dark">
                {{ riskLabel(c.risk_level) }}
              </el-tag>
            </div>
          </div>
        </div>

        <!-- Center: Gauge + Trend -->
        <div class="center-panel">
          <div class="chart-card">
            <div class="chart-title">风险概率仪表盘</div>
            <div ref="gaugeRef" style="height:320px"></div>
          </div>
          <div class="chart-card" style="margin-top:20px">
            <div class="chart-title">近12个月风险概率趋势</div>
            <div ref="trendRef" style="height:280px"></div>
          </div>
        </div>

        <!-- Right: Risk Interpretation + Radar -->
        <div class="right-panel">
          <div class="chart-card">
            <div class="chart-title">风险解读</div>
            <div class="risk-interpretation">
              <p>系统基于随机森林模型，综合评估以下指标判断金融危机风险：</p>
              <ul>
                <li><strong>VIX恐慌指数：</strong>超过30通常意味着市场极度恐慌</li>
                <li><strong>期限利差（10Y-2Y）：</strong>倒挂（负值）是经济衰退的经典预警信号</li>
                <li><strong>GDP增长率：</strong>连续两个季度负增长即技术性衰退</li>
                <li><strong>CPI通胀率：</strong>过高（&gt;5%）或过低（&lt;0%）均代表经济不稳定</li>
                <li><strong>失业率：</strong>快速攀升往往伴随经济下行</li>
              </ul>
              <p class="risk-note">各指标权重由机器学习模型根据历史危机数据自动学习得出</p>
            </div>
          </div>
          <div class="chart-card" style="margin-top:20px">
            <div class="chart-title">指标雷达图</div>
            <div ref="radarRef" style="height:280px"></div>
          </div>
        </div>
      </div>

      <!-- Recommendation -->
      <div v-if="prediction" class="chart-card recommendation-card" style="margin-top:20px">
        <div class="chart-title">预警建议</div>
        <p class="recommendation-text">{{ prediction.recommendation }}</p>
      </div>

      <!-- AI Analysis -->
      <div v-if="prediction" class="chart-card" style="margin-top:20px">
        <div class="chart-title" style="display:flex;align-items:center;justify-content:space-between">
          <span>AI 解读</span>
          <el-button type="primary" size="small" :loading="aiLoading" @click="requestAiAnalysis">
            {{ aiAnalysis ? '重新分析' : '请求 AI 分析' }}
          </el-button>
        </div>
        <div v-if="aiAnalysis" class="ai-analysis-text">{{ aiAnalysis }}</div>
        <div v-else class="ai-analysis-placeholder">
          点击"请求 AI 分析"按钮，由 DeepSeek AI 根据当前指标数据解读该国的金融危机风险。
        </div>
      </div>

      <!-- History Table -->
      <div class="chart-card" style="margin-top:20px">
        <div class="chart-title">历史预警记录</div>
        <el-table :data="alertHistory" stripe v-loading="historyLoading">
          <el-table-column label="国家" width="140">
            <template #default="{ row }">{{ row.country_name }}</template>
          </el-table-column>
          <el-table-column label="风险概率" width="100">
            <template #default="{ row }">{{ ((row.risk_probability || 0) * 100).toFixed(1) }}%</template>
          </el-table-column>
          <el-table-column label="风险等级" width="100">
            <template #default="{ row }">
              <el-tag :type="riskTagType(row.risk_level)" size="small" effect="dark">
                {{ riskLabel(row.risk_level) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="alert_date" label="预警日期" width="120" />
          <el-table-column prop="model_version" label="模型版本" width="100" />
        </el-table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import { getCountriesStatus, runPredict, getAlertHistory, getAiAnalysis } from '@/api/alert'

const countries = ref([])
const selectedCountry = ref(null)
const prediction = ref(null)
const alertHistory = ref([])
const historyLoading = ref(false)
const aiLoading = ref(false)
const aiAnalysis = ref('')

const gaugeRef = ref(null)
const trendRef = ref(null)
const radarRef = ref(null)

let gaugeChart, trendChart, radarChart

onMounted(async () => {
  const [statusRes, historyRes] = await Promise.all([
    getCountriesStatus(),
    getAlertHistory({ page: 1, page_size: 10 })
  ])
  if (statusRes.data.code === 200) {
    countries.value = statusRes.data.data || []
    // auto-select first country with alert
    const withAlert = countries.value.find(c => c.has_alert)
    if (withAlert || countries.value.length) {
      selectCountry(withAlert || countries.value[0])
    }
  }
  if (historyRes.data.code === 200) {
    alertHistory.value = historyRes.data.data.records || []
  }
})

async function selectCountry(country) {
  selectedCountry.value = country
  prediction.value = null
  aiAnalysis.value = ''
  try {
    const res = await runPredict(country.id)
    if (res.data.code === 200) {
      prediction.value = res.data.data
      await nextTick()
      renderGauge()
      renderTrend()
      renderRadar()
    }
  } catch (e) {
    console.error(e)
  }
}

async function requestAiAnalysis() {
  if (!selectedCountry.value || !prediction.value) return
  aiLoading.value = true
  aiAnalysis.value = ''
  try {
    const res = await getAiAnalysis(
      selectedCountry.value.id,
      prediction.value.indicator_snapshot
    )
    if (res.data.code === 200) {
      aiAnalysis.value = res.data.data.analysis
    }
  } catch (e) {
    console.error(e)
  } finally {
    aiLoading.value = false
  }
}

function renderGauge() {
  if (!gaugeRef.value || !prediction.value) return
  if (!gaugeChart) gaugeChart = echarts.init(gaugeRef.value)
  const prob = prediction.value.probability * 100

  gaugeChart.setOption({
    series: [{
      type: 'gauge',
      startAngle: 210, endAngle: -30,
      min: 0, max: 100,
      axisLine: { lineStyle: { color: [[0.3, '#0f9d58'], [0.5, '#f4b400'], [0.7, '#db4437'], [1, '#c62828']] } },
      pointer: { itemStyle: { color: '#1a73e8' } },
      detail: { formatter: '{value}%', fontSize: 24, offsetCenter: [0, '60%'] },
      data: [{ value: +prob.toFixed(1) }]
    }]
  })
}

function renderTrend() {
  if (!trendRef.value) return
  if (!trendChart) trendChart = echarts.init(trendRef.value)
  // fetch history for trend
  historyLoading.value = true
  getAlertHistory({ country_id: selectedCountry.value?.id, page: 1, page_size: 12 }).then(res => {
    historyLoading.value = false
    if (res.data.code !== 200) return
    const records = (res.data.data.records || []).reverse()
    const months = records.map(r => r.alert_date || '')
    const data = records.map(r => +(r.risk_probability || 0))

    trendChart.setOption({
      tooltip: { trigger: 'axis' },
      grid: { top: 10, left: 50, right: 20, bottom: 30 },
      xAxis: { type: 'category', data: months },
      yAxis: { type: 'value', min: 0, max: 1, axisLabel: { formatter: v => `${(v * 100).toFixed(0)}%` } },
      series: [{
        type: 'line', data, smooth: true,
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(219,68,55,0.3)' }, { offset: 1, color: 'rgba(15,157,88,0.05)' }
          ])
        },
        lineStyle: { color: '#1a73e8', width: 2 },
        markLine: { silent: true, symbol: 'none', data: [
          { yAxis: 0.3, lineStyle: { color: '#0f9d58', type: 'dashed' } },
          { yAxis: 0.5, lineStyle: { color: '#f4b400', type: 'dashed' } },
          { yAxis: 0.7, lineStyle: { color: '#db4437', type: 'dashed' } }
        ]}
      }]
    })
  })
}

function renderRadar() {
  if (!radarRef.value || !prediction.value) return
  if (!radarChart) radarChart = echarts.init(radarRef.value)
  const snap = prediction.value.indicator_snapshot || {}
  const keys = Object.keys(snap).filter(k => snap[k]?.value != null)
  const indicator = keys.map(k => ({
    name: snap[k].display_name || k,
    max: Math.max((snap[k].value || 0) * 1.5, Math.abs(snap[k].value || 0) + 2, 5)
  }))
  const values = keys.map(k => snap[k].value ?? 0)

  radarChart.setOption({
    radar: { indicator },
    series: [{ type: 'radar', data: [{ value: values, name: '当前值' }], areaStyle: { opacity: 0.25 } }]
  })
}

function riskTagType(level) {
  return { low: 'success', medium: 'warning', high: 'danger', critical: '' }[level] || 'danger'
}
function riskLabel(level) {
  return { low: '低', medium: '中', high: '高', critical: '极高' }[level] || level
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

.alert-layout {
  display: grid;
  grid-template-columns: 240px 1fr 300px;
  gap: 20px;
}
.country-panel {
  background: var(--card-bg);
  border-radius: var(--radius);
  padding: 20px;
  box-shadow: var(--shadow);
  max-height: 600px;
  overflow-y: auto;
}
.country-panel h3 { font-size: 15px; margin-bottom: 12px; }
.country-list { display: flex; flex-direction: column; gap: 4px; }
.country-card {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 10px;
  border-radius: 6px;
  cursor: pointer;
  transition: var(--transition);
  border: 2px solid transparent;
}
.country-card:hover { background: #f0f2f5; }
.country-card.active { border-color: var(--primary-color); background: #e8f0fe; }
.country-flag { font-size: 18px; }
.country-name { flex: 1; font-weight: 500; font-size: 13px; }

.risk-interpretation {
  padding: 8px 0;
  font-size: 13px;
  line-height: 1.8;
  color: var(--text-secondary);
}
.risk-interpretation p {
  margin-bottom: 10px;
}
.risk-interpretation ul {
  padding-left: 18px;
  margin-bottom: 10px;
}
.risk-interpretation li {
  margin-bottom: 6px;
  line-height: 1.7;
}
.risk-interpretation .risk-note {
  font-size: 12px;
  color: var(--text-muted);
  font-style: italic;
  border-top: 1px solid var(--border-color);
  padding-top: 10px;
  margin-bottom: 0;
}

.recommendation-text {
  font-size: 15px;
  line-height: 1.8;
  color: var(--text-secondary);
  padding: 12px 0;
}

.ai-analysis-text {
  font-size: 14px;
  line-height: 1.9;
  color: var(--text-primary);
  padding: 16px 0;
  white-space: pre-wrap;
  word-break: break-word;
}

.ai-analysis-placeholder {
  font-size: 13px;
  color: var(--text-muted);
  padding: 16px 0;
  text-align: center;
}

@media (max-width: 1200px) {
  .alert-layout { grid-template-columns: 1fr; }
}
</style>
