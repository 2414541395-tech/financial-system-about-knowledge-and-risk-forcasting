<template>
  <div class="simulation-page">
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
        <h1>危机模拟推演</h1>
        <p>基于历史危机相关性矩阵，模拟金融冲击的全球传导</p>
      </div>

      <el-steps :active="activeStep" align-center finish-status="success" style="margin-bottom:32px">
        <el-step title="选择危机模板" />
        <el-step title="调整推演参数" />
        <el-step title="查看推演结果" />
      </el-steps>

      <!-- Step 1: Crisis Template -->
      <div v-if="activeStep === 0" class="step-content">
        <h3 class="step-title">选择历史危机事件作为推演模板</h3>
        <div v-if="eventsLoading" class="loading-center"><el-icon class="is-loading" :size="24"><Loading /></el-icon></div>
        <div v-else class="card-grid">
          <div v-for="event in crisisEvents" :key="event.id"
            :class="['crisis-card', { selected: selectedCrisis?.id === event.id }]"
            @click="selectedCrisis = event">
            <div class="crisis-color" :style="{ background: event.color_code || '#ff4757' }"></div>
            <div class="crisis-info">
              <h4>{{ event.name }}</h4>
              <p>{{ formatDate(event.start_date) }} ~ {{ formatDate(event.end_date) }}</p>
              <el-rate v-model="event.severity_level" disabled show-score text-color="#ff4757" size="small" />
            </div>
          </div>
        </div>
        <div class="step-actions">
          <el-button type="primary" :disabled="!selectedCrisis" @click="activeStep = 1">下一步</el-button>
        </div>
      </div>

      <!-- Step 2: Parameters -->
      <div v-if="activeStep === 1" class="step-content">
        <h3 class="step-title">调整推演参数</h3>
        <div class="params-panel">
          <div class="param-item">
            <span class="param-label">GDP冲击幅度: {{ gdpShock }}%</span>
            <el-slider v-model="gdpShock" :min="-10" :max="0" :step="0.5" show-input />
          </div>
          <div class="param-item">
            <span class="param-label">利率变动: {{ rateChange }} 百分点</span>
            <el-slider v-model="rateChange" :min="-2" :max="5" :step="0.25" show-input />
          </div>
          <div class="param-item">
            <span class="param-label">VIX目标值: {{ vixSpike }}</span>
            <el-slider v-model="vixSpike" :min="20" :max="80" :step="5" show-input />
          </div>
          <div class="param-item">
            <span class="param-label">冲击源国家</span>
            <el-select v-model="shockCountryId" placeholder="选择国家" style="width:260px">
              <el-option v-for="c in countries" :key="c.id" :label="c.name" :value="c.id" />
            </el-select>
          </div>
        </div>
        <div class="step-actions">
          <el-button @click="activeStep = 0">上一步</el-button>
          <el-button type="primary" :disabled="!shockCountryId" :loading="simulating" @click="runSim">开始推演</el-button>
        </div>
      </div>

      <!-- Step 3: Results -->
      <div v-if="activeStep === 2" class="step-content">
        <!-- Summary -->
        <div class="chart-card simulation-summary">
          <div class="chart-title">推演说明</div>
          <p>推演基于历史危机期间各国股指收益率的相关性矩阵，结合用户设定的冲击参数（GDP冲击幅度、利率变动、VIX目标值），模拟危机从冲击源国向全球的传导过程。影响程度 = 冲击幅度 × 历史相关系数 × 传导系数。</p>
        </div>
        <div class="results-grid">
          <div class="chart-card">
            <div class="chart-title">各国受影响程度排名</div>
            <div ref="barRef" style="height:380px"></div>
            <p class="chart-desc">排名基于冲击传导模型计算，GDP跌幅越大、风险概率越高，表示该国受危机影响越严重</p>
          </div>
          <div class="chart-card">
            <div class="chart-title">全球冲击热力图</div>
            <RiskMap :countries="resultCountries" value-key="gdp_impact" />
            <p class="chart-desc">颜色从绿到红表示受影响程度由轻到重，冲击强度基于历史相关性矩阵推导</p>
          </div>
          <div class="chart-card" style="grid-column:1/-1">
            <div class="chart-title">传播路径桑基图</div>
            <div ref="sankeyRef" style="height:380px"></div>
            <p class="chart-desc">线条粗细代表影响程度，展示了危机从冲击源国向全球传导的路径</p>
          </div>
          <div class="chart-card" style="grid-column:1/-1">
            <div class="chart-title">详细数据表</div>
            <el-table :data="simResults" stripe>
              <el-table-column label="国家" width="140">
                <template #default="{ row }">{{ row.country.name }}</template>
              </el-table-column>
              <el-table-column prop="correlation" label="相关系数" width="100" sortable />
              <el-table-column label="GDP冲击(%)" width="120" sortable>
                <template #default="{ row }">
                  <span :style="{ color: row.gdp_impact < -3 ? 'var(--danger-color)' : '' }">{{ row.gdp_impact }}</span>
                </template>
              </el-table-column>
              <el-table-column label="股市跌幅(%)" width="120" sortable>
                <template #default="{ row }">
                  <span :style="{ color: row.index_drop < -10 ? 'var(--danger-color)' : '' }">{{ row.index_drop }}</span>
                </template>
              </el-table-column>
              <el-table-column label="危机概率" width="120" sortable>
                <template #default="{ row }">{{ (row.probability * 100).toFixed(1) }}%</template>
              </el-table-column>
              <el-table-column label="风险等级" width="100">
                <template #default="{ row }">
                  <el-tag :type="riskTagType(row.risk_level)" size="small" effect="dark">{{ riskLabel(row.risk_level) }}</el-tag>
                </template>
              </el-table-column>
            </el-table>
          </div>
        </div>
        <div class="step-actions">
          <el-button @click="activeStep = 1">调整参数</el-button>
          <el-button type="primary" @click="saveResult">保存推演结果</el-button>
        </div>
      </div>
    </div>

    <!-- History Records -->
    <div class="page-container" style="padding-top:0">
      <div class="chart-card">
        <div class="chart-title">历史推演记录</div>
        <el-table :data="historyRecords" stripe v-loading="historyLoading" empty-text="暂无推演记录">
          <el-table-column label="推演时间" width="160">
            <template #default="{ row }">{{ formatDate(row.create_time) }}</template>
          </el-table-column>
          <el-table-column label="基准危机" width="200">
            <template #default="{ row }">{{ row.base_crisis_name || '自定义' }}</template>
          </el-table-column>
          <el-table-column label="冲击源" width="120">
            <template #default="{ row }">{{ row.shock_country_name || '--' }}</template>
          </el-table-column>
          <el-table-column label="影响国家数" width="100">
            <template #default="{ row }">{{ row.output_result?.length || 0 }} 个</template>
          </el-table-column>
        </el-table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import { getCrisisEvents, runSimulation, saveSimulation, getSimulationHistory } from '@/api/simulation'
import { getCountries } from '@/api/data'
import { ElMessage } from 'element-plus'
import { Loading } from '@element-plus/icons-vue'
import RiskMap from '@/components/RiskMap.vue'

const activeStep = ref(0)
const crisisEvents = ref([])
const countries = ref([])
const eventsLoading = ref(true)
const selectedCrisis = ref(null)
const shockCountryId = ref(null)
const gdpShock = ref(-5)
const rateChange = ref(2)
const vixSpike = ref(40)
const simulating = ref(false)
const simResults = ref([])
const resultCountries = ref([])

const barRef = ref(null)
const sankeyRef = ref(null)
const historyRecords = ref([])
const historyLoading = ref(false)

onMounted(async () => {
  const [eventsRes, countriesRes] = await Promise.all([
    getCrisisEvents(),
    getCountries()
  ])
  loadHistory()
  if (eventsRes.data.code === 200) {
    crisisEvents.value = eventsRes.data.data || []
  }
  if (countriesRes.data.code === 200) {
    countries.value = countriesRes.data.data || []
  }
  eventsLoading.value = false
})

async function runSim() {
  simulating.value = true
  try {
    const res = await runSimulation({
      base_crisis_id: selectedCrisis.value?.id,
      shock_country_id: shockCountryId.value,
      custom_params: {
        gdp_shock: gdpShock.value,
        rate_change: rateChange.value,
        vix_spike: vixSpike.value
      }
    })
    if (res.data.code === 200) {
      simResults.value = res.data.data.results || []
      const shockSource = res.data.data.shock_source
      resultCountries.value = [
        { ...shockSource, gdp_impact: gdpShock.value, risk_probability: 1 },
        ...simResults.value.map(r => ({ ...r.country, gdp_impact: r.gdp_impact, risk_probability: r.probability }))
      ]
      activeStep.value = 2
      await nextTick()
      renderBarChart()
      renderSankey(res.data.data.propagation_path)
      ElMessage.success('推演完成')
    }
  } catch (e) {
    ElMessage.error('推演失败，请检查后端服务')
  } finally {
    simulating.value = false
  }
}

function renderBarChart() {
  if (!barRef.value) return
  const chart = echarts.init(barRef.value)
  const data = [...simResults.value].sort((a, b) => a.gdp_impact - b.gdp_impact)
  const names = data.map(r => r.country.name)
  const values = data.map(r => r.gdp_impact)

  chart.setOption({
    grid: { top: 5, left: 100, right: 50, bottom: 30 },
    xAxis: { type: 'value', name: 'GDP冲击(%)' },
    yAxis: { type: 'category', data: names },
    series: [{
      type: 'bar',
      data: values.map(v => ({
        value: v,
        itemStyle: { color: v < -3 ? '#db4437' : v < -1 ? '#f4b400' : '#0f9d58' }
      }))
    }]
  })
}

function renderSankey(pathData) {
  if (!sankeyRef.value || !pathData) return
  const chart = echarts.init(sankeyRef.value)
  if (!pathData.nodes?.length) {
    chart.setOption({ title: { text: '暂无传播数据', left: 'center', top: 'center' } })
    return
  }
  chart.setOption({
    tooltip: { trigger: 'item', triggerOn: 'mousemove' },
    series: [{
      type: 'sankey', layout: 'none', emphasis: { focus: 'adjacency' },
      nodeAlign: 'left', data: pathData.nodes,
      links: pathData.links.map(l => ({ source: l.source, target: l.target, value: l.value })),
      label: { fontSize: 12 },
      lineStyle: { color: 'gradient', curveness: 0.5 }
    }]
  })
}

async function loadHistory() {
  historyLoading.value = true
  try {
    const res = await getSimulationHistory({ page: 1, page_size: 5 })
    if (res.data.code === 200) {
      historyRecords.value = res.data.data.records || []
    }
  } catch (e) {
    console.error(e)
  } finally {
    historyLoading.value = false
  }
}

async function saveResult() {
  try {
    await saveSimulation({
      base_crisis_id: selectedCrisis.value?.id,
      shock_country_id: shockCountryId.value,
      input_params: { gdp_shock: gdpShock.value, rate_change: rateChange.value, vix_spike: vixSpike.value },
      results: simResults.value
    })
    ElMessage.success('保存成功')
    loadHistory()
  } catch (e) {
    ElMessage.error('保存失败')
  }
}

function formatDate(d) {
  if (!d) return ''
  return new Date(d).toLocaleDateString('zh-CN')
}
function riskTagType(l) {
  return { low: 'success', medium: 'warning', high: 'danger', critical: '' }[l] || 'danger'
}
function riskLabel(l) {
  return { low: '低', medium: '中', high: '高', critical: '极高' }[l] || l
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

.step-content { margin-top: 20px; }
.step-title { margin-bottom: 20px; font-size: 16px; color: var(--text-primary); }

.crisis-card {
  background: var(--card-bg);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
  overflow: hidden;
  cursor: pointer;
  transition: var(--transition);
  border: 2px solid transparent;
}
.crisis-card:hover { transform: translateY(-2px); }
.crisis-card.selected { border-color: var(--primary-color); }
.crisis-color { height: 6px; }
.crisis-info { padding: 16px; }
.crisis-info h4 { font-size: 15px; margin-bottom: 6px; }
.crisis-info p { font-size: 13px; color: var(--text-secondary); }

.params-panel {
  background: var(--card-bg);
  border-radius: var(--radius);
  padding: 32px;
  box-shadow: var(--shadow);
  max-width: 700px;
}
.param-item { margin-bottom: 28px; }
.param-label { display: block; margin-bottom: 10px; font-weight: 500; }
.step-actions { margin-top: 32px; display: flex; gap: 12px; justify-content: center; }
.results-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
.chart-desc {
  margin-top: 10px;
  font-size: 12px;
  color: var(--text-muted);
  line-height: 1.6;
  padding: 0 4px;
}
.simulation-summary {
  grid-column: 1 / -1;
}
.simulation-summary p {
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.8;
}
</style>
