<template>
  <div ref="chartRef" :style="{ height: height + 'px' }"></div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import * as echarts from 'echarts'

const props = defineProps({
  countries: { type: Array, default: () => [] },
  valueKey: { type: String, default: 'risk_probability' },
  height: { type: Number, default: 380 }
})

const chartRef = ref(null)
let chartInstance = null

onMounted(() => renderChart())

watch(() => props.countries, () => renderChart(), { deep: true })

function renderChart() {
  if (!chartRef.value) return
  if (!chartInstance) chartInstance = echarts.init(chartRef.value)

  const data = [...props.countries]
  const allValues = data.map(c => c[props.valueKey] ?? c.risk_probability ?? 0)
  const minVal = Math.min(...allValues)
  const maxVal = Math.max(...allValues)

  data.sort((a, b) => {
    const aVal = a[props.valueKey] ?? a.risk_probability ?? 0
    const bVal = b[props.valueKey] ?? b.risk_probability ?? 0
    return aVal - bVal
  })

  if (!data.length) {
    chartInstance.setOption({ title: { text: '暂无数据', left: 'center', top: 'center' } })
    return
  }

  const names = data.map(c => `${c.code} ${c.name}`)
  const values = data.map(c => c[props.valueKey] ?? c.risk_probability ?? 0)

  // Color: determine range type
  // For gdp_impact-like data (negative range): deep red → orange → yellow → green
  // For probability-like data (0-1): green → yellow → orange → red
  const isNegativeRange = maxVal <= 0
  const isProbability = minVal >= 0 && maxVal <= 1

  function getColor(val) {
    if (isNegativeRange) {
      // gdp_impact: -10 → green(0), -5 → yellow, -2 → orange, 0 → red
      if (val <= -7) return '#c62828'
      if (val <= -4) return '#db4437'
      if (val <= -2) return '#f4b400'
      if (val <= -1) return '#fdd835'
      return '#0f9d58'
    }
    if (isProbability) {
      if (val >= 0.7) return '#c62828'
      if (val >= 0.5) return '#db4437'
      if (val >= 0.3) return '#f4b400'
      return '#0f9d58'
    }
    // fallback: scale relative to min/max
    const ratio = (val - minVal) / (maxVal - minVal || 1)
    if (ratio >= 0.8) return '#c62828'
    if (ratio >= 0.5) return '#db4437'
    if (ratio >= 0.2) return '#f4b400'
    return '#0f9d58'
  }

  function formatValue(val) {
    if (isProbability) return `${(val * 100).toFixed(1)}%`
    if (isNegativeRange) return `${val.toFixed(1)}%`
    return val.toFixed(2)
  }

  // X-axis range
  let xMin, xMax, xFormatter
  if (isProbability) {
    xMin = 0
    xMax = 1
    xFormatter = v => `${(v * 100).toFixed(0)}%`
  } else if (isNegativeRange) {
    xMin = Math.floor(minVal / 2) * 2
    xMax = 0
    xFormatter = v => `${v}%`
  } else {
    xMin = minVal
    xMax = maxVal
    xFormatter = v => v.toFixed(1)
  }

  chartInstance.setOption({
    tooltip: {
      trigger: 'axis',
      formatter: params => {
        const p = params[0]
        return `${p.name}: ${formatValue(p.value)}`
      }
    },
    grid: { top: 10, left: 120, right: 60, bottom: 20 },
    xAxis: { type: 'value', min: xMin, max: xMax, axisLabel: { formatter: xFormatter } },
    yAxis: { type: 'category', data: names, inverse: true },
    series: [{
      type: 'bar',
      data: values.map(v => ({
        value: v,
        itemStyle: { color: getColor(v), borderRadius: [0, 6, 6, 0] }
      })),
      label: {
        show: true,
        position: 'right',
        formatter: p => formatValue(p.value)
      }
    }]
  })
}
</script>
