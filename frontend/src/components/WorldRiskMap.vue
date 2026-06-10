<template>
  <div ref="chartRef" :style="{ height: height + 'px', width: '100%' }"></div>
</template>

<script setup>
import { ref, onMounted, watch, onBeforeUnmount } from 'vue'
import * as echarts from 'echarts'

const props = defineProps({
  countries: { type: Array, default: () => [] },
  height: { type: Number, default: 420 }
})

const chartRef = ref(null)
let chartInstance = null
let mapRegistered = false

const COUNTRY_NAME_MAP = {
  US: 'United States', CN: 'China', JP: 'Japan', DE: 'Germany',
  GB: 'United Kingdom', KR: 'South Korea', TH: 'Thailand',
  ID: 'Indonesia', BR: 'Brazil', RU: 'Russia',
}

function riskColor(prob) {
  if (prob >= 0.7) return '#c62828'
  if (prob >= 0.5) return '#db4437'
  if (prob >= 0.3) return '#f4b400'
  return '#0f9d58'
}

function getRiskLevel(prob) {
  if (prob >= 0.7) return '极高风险'
  if (prob >= 0.5) return '高风险'
  if (prob >= 0.3) return '中风险'
  return '低风险'
}

async function registerWorldMap() {
  if (mapRegistered) return
  try {
    const resp = await fetch('https://cdn.jsdelivr.net/npm/echarts/map/json/world.json')
    const geoJson = await resp.json()
    echarts.registerMap('world', geoJson)
    mapRegistered = true
  } catch (e) {
    console.error('世界地图加载失败', e)
  }
}

function renderChart() {
  if (!chartRef.value || !mapRegistered) return
  if (!chartInstance) chartInstance = echarts.init(chartRef.value)

  const countryMap = {}
  for (const c of props.countries) {
    const name = COUNTRY_NAME_MAP[c.code]
    if (name) countryMap[name] = c
  }

  const mapData = Object.entries(countryMap).map(([name, c]) => ({
    name,
    value: c.risk_probability || 0,
    itemStyle: { color: riskColor(c.risk_probability || 0) }
  }))

  chartInstance.setOption({
    tooltip: {
      trigger: 'item',
      backgroundColor: '#fff',
      borderColor: '#e4e7ed',
      borderWidth: 1,
      padding: [10, 14],
      textStyle: { fontSize: 13 },
      formatter: params => {
        const c = countryMap[params.name]
        if (!c) return params.name
        const p = (c.risk_probability || 0) * 100
        return `<strong>${c.name}</strong><br/>
                风险概率：<span style="font-family:monospace">${p.toFixed(1)}%</span><br/>
                风险等级：<span style="color:${riskColor(c.risk_probability || 0)};font-weight:600">${getRiskLevel(c.risk_probability || 0)}</span>`
      }
    },
    visualMap: { show: false, min: 0, max: 1 },
    series: [{
      type: 'map',
      map: 'world',
      roam: true,
      selectedMode: false,
      label: { show: true, fontSize: 10, color: '#333' },
      emphasis: {
        label: { show: true, fontSize: 13, fontWeight: 'bold', color: '#1a73e8' },
        itemStyle: { areaColor: '#e8f0fe', borderColor: '#1a73e8', borderWidth: 1 }
      },
      itemStyle: {
        areaColor: '#f0f0f0',
        borderColor: '#ddd',
        borderWidth: 0.5
      },
      data: mapData
    }]
  })
  chartInstance.resize()
}

onMounted(async () => {
  await registerWorldMap()
  renderChart()
})
watch(() => props.countries, () => renderChart(), { deep: true })
onBeforeUnmount(() => { chartInstance?.dispose(); chartInstance = null })
</script>
