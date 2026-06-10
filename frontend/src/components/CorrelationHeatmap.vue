<template>
  <div ref="heatmapRef" :style="{ height: height + 'px' }"></div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import * as echarts from 'echarts'

const props = defineProps({
  data: { type: Object, default: () => ({}) },
  height: { type: Number, default: 380 }
})

const heatmapRef = ref(null)
let chartInstance = null

onMounted(() => {
  renderChart()
})

watch(() => props.data, () => renderChart(), { deep: true })

function renderChart() {
  if (!heatmapRef.value) return
  if (!chartInstance) chartInstance = echarts.init(heatmapRef.value)

  const countries = props.data.countries || []
  const matrix = props.data.matrix || []

  if (!countries.length) return

  const seriesData = []
  countries.forEach((c1, i) => {
    countries.forEach((c2, j) => {
      seriesData.push([i, j, matrix[i]?.[j] ?? 0])
    })
  })

  chartInstance.setOption({
    tooltip: { position: 'top' },
    grid: { top: 10, left: 60, right: 20, bottom: 60 },
    xAxis: { type: 'category', data: countries, axisLabel: { rotate: 45 } },
    yAxis: { type: 'category', data: countries },
    visualMap: {
      min: -1, max: 1,
      inRange: { color: ['#313695', '#4575b4', '#fee090', '#d73027', '#a50026'] },
      bottom: 0
    },
    series: [{
      type: 'heatmap',
      data: seriesData,
      label: { show: true, formatter: p => p.value[2].toFixed(2), fontSize: 10 },
      emphasis: { itemStyle: { shadowBlur: 10, shadowColor: 'rgba(0,0,0,0.5)' } }
    }]
  })
}
</script>
