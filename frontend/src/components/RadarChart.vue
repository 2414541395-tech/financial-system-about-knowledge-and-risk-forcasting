<template>
  <div ref="radarRef" :style="{ height: height + 'px' }"></div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import * as echarts from 'echarts'

const props = defineProps({
  indicators: { type: Array, default: () => [] },
  values: { type: Array, default: () => [] },
  name: { type: String, default: '当前值' },
  height: { type: Number, default: 300 }
})

const radarRef = ref(null)
let chartInstance = null

onMounted(() => {
  renderChart()
})

watch(() => [props.indicators, props.values], () => renderChart(), { deep: true })

function renderChart() {
  if (!radarRef.value) return
  if (!chartInstance) chartInstance = echarts.init(radarRef.value)

  if (!props.indicators.length) return

  const maxValues = props.values.map(v => Math.max(v * 1.5, v + 2))
  const radarIndicators = props.indicators.map((name, i) => ({
    name, max: maxValues[i]
  }))

  chartInstance.setOption({
    legend: { bottom: 0 },
    radar: { indicator: radarIndicators },
    series: [{
      type: 'radar',
      data: [{ value: props.values, name: props.name }],
      areaStyle: { opacity: 0.3 }
    }]
  })
}
</script>
