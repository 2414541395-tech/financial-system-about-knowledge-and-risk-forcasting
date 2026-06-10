<template>
  <div ref="sankeyRef" :style="{ height: height + 'px' }"></div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import * as echarts from 'echarts'

const props = defineProps({
  data: { type: Object, default: () => ({ nodes: [], links: [] }) },
  height: { type: Number, default: 400 }
})

const sankeyRef = ref(null)
let chartInstance = null

onMounted(() => {
  renderChart()
})

watch(() => props.data, () => renderChart(), { deep: true })

function renderChart() {
  if (!sankeyRef.value) return
  if (!chartInstance) chartInstance = echarts.init(sankeyRef.value)

  if (!props.data.nodes?.length) {
    chartInstance.setOption({ title: { text: '暂无数据', left: 'center', top: 'center' } })
    return
  }

  chartInstance.setOption({
    tooltip: { trigger: 'item', triggerOn: 'mousemove' },
    series: [{
      type: 'sankey',
      layout: 'none',
      emphasis: { focus: 'adjacency' },
      nodeAlign: 'left',
      data: props.data.nodes,
      links: props.data.links.map(l => ({
        source: l.source,
        target: l.target,
        value: l.value
      })),
      label: { fontSize: 12 },
      lineStyle: { color: 'gradient', curveness: 0.5 }
    }]
  })
}
</script>
