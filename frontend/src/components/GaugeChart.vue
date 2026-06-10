<template>
  <div ref="gaugeRef" :style="{ height: height + 'px' }"></div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import * as echarts from 'echarts'

const props = defineProps({
  value: { type: Number, default: 0 },
  title: { type: String, default: '风险概率' },
  max: { type: Number, default: 100 },
  height: { type: Number, default: 300 }
})

const gaugeRef = ref(null)
let chartInstance = null

onMounted(() => {
  renderChart()
})

watch(() => props.value, () => renderChart())

function renderChart() {
  if (!gaugeRef.value) return
  if (!chartInstance) chartInstance = echarts.init(gaugeRef.value)

  chartInstance.setOption({
    title: { text: props.title, left: 'center', bottom: 10, textStyle: { fontSize: 14 } },
    series: [{
      type: 'gauge',
      startAngle: 210, endAngle: -30,
      min: 0, max: props.max,
      axisLine: {
        lineStyle: {
          color: [
            [0.3, '#0f9d58'], [0.5, '#f4b400'], [0.7, '#db4437'], [1, '#c62828']
          ]
        }
      },
      pointer: { itemStyle: { color: '#1a73e8' } },
      detail: {
        formatter: props.max === 1 ? '{value}%' : '{value}',
        fontSize: 24,
        offsetCenter: [0, '60%']
      },
      data: [{
        value: props.max === 1 ? (props.value * 100).toFixed(1) : props.value
      }]
    }]
  })
}
</script>
