<template>
  <div>
    <h2 class="admin-page-title">数据统计看板</h2>

    <div class="stats-row">
      <div class="stat-card" v-for="card in statCards" :key="card.label">
        <div class="stat-value">{{ card.value }}</div>
        <div class="stat-label">{{ card.label }}</div>
      </div>
    </div>

    <div class="charts-row">
      <div class="chart-card">
        <div class="chart-title">各国数据量分布</div>
        <div ref="pieRef" style="height: 300px"></div>
      </div>
      <div class="chart-card">
        <div class="chart-title">预警趋势（近12个月）</div>
        <div ref="trendRef" style="height: 300px"></div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import { getDataStatus } from '@/api/admin'

const pieRef = ref(null)
const trendRef = ref(null)

const statCards = ref([
  { label: '宏观数据条数', value: 2500 },
  { label: '市场数据条数', value: 45000 },
  { label: '利率数据条数', value: 12000 },
  { label: '危机事件', value: 5 },
  { label: '知识库文章', value: 15 },
  { label: '预警记录', value: 230 },
  { label: '模拟推演', value: 45 }
])

const alertTrend = ref([])
const dataByCountry = ref([])

onMounted(async () => {
  try {
    const res = await getDataStatus()
    if (res.data.code === 200) {
      const d = res.data.data
      statCards.value[0].value = d.macro_data_count
      statCards.value[1].value = d.market_data_count
      statCards.value[2].value = d.interest_rate_count
      statCards.value[3].value = d.crisis_event_count
      statCards.value[4].value = d.article_count
      statCards.value[5].value = d.alert_count
      statCards.value[6].value = d.simulation_count
      alertTrend.value = d.alert_trend || []
      dataByCountry.value = d.data_by_country || []
    }
  } catch (e) {
    console.error('Failed to load stats', e)
  }

  await nextTick()
  renderCharts()
})

function renderCharts() {
  if (pieRef.value) {
    const pieChart = echarts.init(pieRef.value)
    pieChart.setOption({
      tooltip: { trigger: 'item' },
      series: [{
        type: 'pie',
        radius: ['40%', '70%'],
        data: dataByCountry.value.length
          ? dataByCountry.value.map(c => ({ name: c.name, value: c.count }))
          : statCards.value.map(c => ({ name: c.label, value: c.value }))
      }]
    })
  }

  if (trendRef.value) {
    const trendChart = echarts.init(trendRef.value)
    const months = alertTrend.value.map(t => t.month)
    const counts = alertTrend.value.map(t => t.count)
    trendChart.setOption({
      tooltip: { trigger: 'axis' },
      grid: { top: 20, left: 50, right: 20, bottom: 30 },
      xAxis: { type: 'category', data: months.length ? months : ['暂无数据'] },
      yAxis: { type: 'value' },
      series: [{
        type: 'bar', data: counts.length ? counts : [0],
        itemStyle: { color: '#1a73e8', borderRadius: [4,4,0,0] }
      }]
    })
  }
}
</script>

<style scoped>
.admin-page-title {
  font-size: 20px;
  font-weight: 600;
  margin-bottom: 24px;
}

.stats-row {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 16px;
  margin-bottom: 24px;
}

.charts-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
}

@media (max-width: 1200px) {
  .stats-row { grid-template-columns: repeat(4, 1fr); }
}
</style>
