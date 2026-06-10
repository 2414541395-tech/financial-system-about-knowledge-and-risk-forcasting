<template>
  <div class="data-browse-page">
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
        <h1>数据浏览与查询</h1>
        <p>浏览全球宏观经济指标、金融市场数据与利率数据</p>
      </div>

      <!-- Filter Bar -->
      <div class="filter-bar">
        <div class="filter-row">
          <div class="filter-item">
            <span class="filter-label">国家</span>
            <el-select v-model="selectedCountries" multiple placeholder="全部国家" collapse-tags @change="fetchData" :disabled="isUsOnly">
              <el-option v-for="c in countries" :key="c.id" :label="c.name" :value="c.id" :disabled="isUsOnly && c.id !== 1" />
            </el-select>
            <el-tag v-if="isUsOnly" type="warning" size="small" effect="light" style="margin-left:6px">仅美国</el-tag>
          </div>
          <div class="filter-item">
            <span class="filter-label">指标</span>
            <div class="indicator-tabs">
              <span v-for="ind in indicatorTypes" :key="ind.key"
                :class="['indicator-tab', { active: activeIndicator === ind.key }]"
                @click="switchIndicator(ind.key)">
                {{ ind.label }}
              </span>
            </div>
          </div>
        </div>
      </div>

      <!-- US-only hint -->
      <el-alert v-if="isUsOnly" title="此指标仅美国可用，已自动切换至美国数据" type="info" :closable="false" show-icon style="margin-top:16px" />

      <!-- Data range hint -->
      <p v-if="dataRangeText" class="data-range-hint">📊 数据范围：{{ dataRangeText }}</p>

      <!-- Chart -->
      <div class="chart-card" style="margin-top:20px">
        <div class="chart-title">
          {{ currentLabel }}
          <el-radio-group v-model="chartType" size="small" style="float:right">
            <el-radio-button value="line">折线图</el-radio-button>
            <el-radio-button value="bar">柱状图</el-radio-button>
          </el-radio-group>
        </div>
        <div v-show="!chartEmpty" ref="chartRef" style="height:400px"></div>
        <div v-if="chartEmpty && !loading" class="empty-state">暂无数据</div>
      </div>

      <!-- Table -->
      <div class="chart-card" style="margin-top:20px">
        <div class="chart-title">数据明细</div>
        <el-table :data="pagedTableData" stripe v-loading="loading">
          <el-table-column label="国家" width="140">
            <template #default="{ row }">{{ row.country_name }}</template>
          </el-table-column>
          <el-table-column :prop="isYearly ? 'year' : 'record_date'" :label="isYearly ? '年份' : '日期'" width="130" />
          <el-table-column :label="currentLabel" sortable>
            <template #default="{ row }">{{ row.display_value }} {{ currentUnit }}</template>
          </el-table-column>
        </el-table>
        <el-pagination v-if="tableData.length > 20" v-model:current-page="currentPage" :page-size="20" :total="tableData.length" layout="prev, pager, next" small />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch, nextTick } from 'vue'
import * as echarts from 'echarts'
import { getCountries, getIndicatorTypes, getMacroData, getMarketData, getTimeseries } from '@/api/data'

const countries = ref([])
const indicatorTypes = ref([])
const selectedCountries = ref([])
const activeIndicator = ref('GDP_growth')
const chartType = ref('line')
const chartRef = ref(null)
const tableData = ref([])
const currentPage = ref(1)
const loading = ref(false)
let chartInstance = null
let requestId = 0

const yearlySet = new Set(['GDP_growth', 'CPI', 'unemployment'])
const isYearly = computed(() => yearlySet.has(activeIndicator.value))

const usOnlyIndicators = new Set(['VIX', 'term_spread'])
const isUsOnly = computed(() => usOnlyIndicators.has(activeIndicator.value))

const currentLabel = computed(() => {
  const found = indicatorTypes.value.find(i => i.key === activeIndicator.value)
  return found?.label || activeIndicator.value
})
const currentUnit = computed(() => {
  const found = indicatorTypes.value.find(i => i.key === activeIndicator.value)
  return found?.unit || ''
})

const chartEmpty = computed(() => !tableData.value.length)

const pagedTableData = computed(() => {
  const start = (currentPage.value - 1) * 20
  return tableData.value.slice(start, start + 20)
})

const dataRangeText = computed(() => {
  const arr = tableData.value
  if (!arr.length) return ''
  const xKey = isYearly.value ? 'year' : 'record_date'
  const vals = arr.map(r => r[xKey]).filter(Boolean)
  if (!vals.length) return ''
  const min = Math.min(...vals)
  const max = Math.max(...vals)
  return isYearly.value ? `${min} ~ ${max}` : `${min} ~ ${max}`
})

onMounted(async () => {
  const [cRes, iRes] = await Promise.all([getCountries(), getIndicatorTypes()])
  if (cRes.data.code === 200) {
    countries.value = cRes.data.data
    selectedCountries.value = cRes.data.data.map(c => c.id)
  }
  if (iRes.data.code === 200) {
    indicatorTypes.value = iRes.data.data
  }
  await fetchData()
})

function switchIndicator(key) {
  activeIndicator.value = key
  tableData.value = []
  // US-only 指标强制只选美国
  if (usOnlyIndicators.has(key)) {
    selectedCountries.value = [1]
  }
  fetchData()
}

// chartType 变化只重新渲染
watch(chartType, () => renderChart())

async function fetchData() {
  if (!selectedCountries.value.length) return
  const rid = ++requestId

  loading.value = true
  try {
    const ids = selectedCountries.value.join(',')
    const indicator = activeIndicator.value
    let res

    if (indicator === 'term_spread') {
      res = await getTimeseries({ country_id: 1, indicators: 'term_spread' })
    } else if (isYearly.value) {
      res = await getMacroData({ country_ids: ids, indicator })
    } else {
      res = await getMarketData({ country_ids: ids, type: indicator })
    }

    if (rid !== requestId) return

    if (res.data.code === 200) {
      if (indicator === 'term_spread') {
        const series = res.data.data?.series?.term_spread
        const country = res.data.data?.country
        tableData.value = series
          ? series.dates.map((d, i) => ({
              country_id: country?.id || 1,
              country_name: country?.name || '美国',
              record_date: d,
              display_value: series.values[i]
            }))
          : []
      } else if (isYearly.value) {
        tableData.value = (res.data.data || []).map(r => ({ ...r, display_value: r.value ?? null }))
      } else {
        tableData.value = (res.data.data || []).map(r => ({ ...r, display_value: r.close_price ?? r.open_price ?? null }))
      }
      currentPage.value = 1
      await nextTick()
      renderChart()
    }
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

function renderChart() {
  if (!chartRef.value || !tableData.value.length) return
  if (!chartInstance) chartInstance = echarts.init(chartRef.value)

  const dataByCountry = {}
  tableData.value.forEach(row => {
    const key = row.country_name
    if (!dataByCountry[key]) dataByCountry[key] = []
    dataByCountry[key].push(row)
  })

  const xKey = isYearly.value ? 'year' : 'record_date'
  const allX = [...new Set(tableData.value.map(r => r[xKey]))].sort()

  const series = Object.entries(dataByCountry).map(([name, rows]) => {
    const xToVal = {}
    rows.forEach(r => { xToVal[r[xKey]] = r.display_value })
    return {
      name,
      type: chartType.value,
      data: allX.map(x => xToVal[x] ?? null),
      smooth: chartType.value === 'line',
      connectNulls: true
    }
  })

  chartInstance.setOption({
    tooltip: { trigger: 'axis' },
    legend: { type: 'scroll', top: 5 },
    grid: { top: 40, left: 60, right: 20, bottom: 40 },
    xAxis: { type: 'category', data: allX },
    yAxis: { type: 'value', axisLabel: { formatter: `{value} ${currentUnit.value}` } },
    series
  }, true)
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

.data-range-hint {
  margin-top: 16px;
  margin-bottom: 0;
  font-size: 13px;
  color: var(--text-muted);
}

.filter-bar {
  background: var(--card-bg);
  border-radius: var(--radius);
  padding: 20px;
  box-shadow: var(--shadow);
}
.filter-row {
  display: flex;
  align-items: center;
  gap: 24px;
  flex-wrap: wrap;
}
.filter-row + .filter-row { margin-top: 14px; }
.filter-item { display: flex; align-items: center; gap: 8px; }
.filter-label { font-size: 13px; color: var(--text-secondary); white-space: nowrap; }

.indicator-tabs { display: flex; }
.indicator-tab {
  padding: 6px 14px;
  border: 1px solid var(--border-color);
  cursor: pointer;
  font-size: 13px;
  color: var(--text-secondary);
  background: #fff;
  transition: var(--transition);
}
.indicator-tab:first-child { border-radius: 4px 0 0 4px; }
.indicator-tab:last-child { border-radius: 0 4px 4px 0; }
.indicator-tab.active { background: var(--primary-color); color: #fff; border-color: var(--primary-color); }
</style>
