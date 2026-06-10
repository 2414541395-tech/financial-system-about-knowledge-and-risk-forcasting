<template>
  <div ref="klineRef" :style="{ height: height + 'px' }"></div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import * as echarts from 'echarts'

const props = defineProps({
  data: { type: Array, default: () => [] },
  title: { type: String, default: '' },
  height: { type: Number, default: 400 }
})

const klineRef = ref(null)
let chartInstance = null

onMounted(() => {
  renderChart()
})

watch(() => props.data, () => renderChart(), { deep: true })

function renderChart() {
  if (!klineRef.value) return
  if (!chartInstance) chartInstance = echarts.init(klineRef.value)

  if (!props.data.length) {
    chartInstance.setOption({ title: { text: '暂无数据', left: 'center', top: 'center' } })
    return
  }

  const dates = props.data.map(d => d[0])
  const values = props.data.map(d => [d[1], d[2], d[3], d[4]])

  chartInstance.setOption({
    tooltip: { trigger: 'axis', axisPointer: { type: 'cross' } },
    grid: { top: 50, left: 80, right: 20, bottom: 40 },
    xAxis: { type: 'category', data: dates },
    yAxis: { type: 'value', scale: true },
    dataZoom: [{ type: 'inside' }, { type: 'slider' }],
    series: [{
      name: props.title,
      type: 'candlestick',
      data: values,
      itemStyle: {
        color: '#ef5350', color0: '#26a69a',
        borderColor: '#ef5350', borderColor0: '#26a69a'
      }
    }]
  })
}
</script>
