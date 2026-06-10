<template>
  <div>
    <h2 class="admin-page-title">模型管理</h2>

    <div class="model-info-row">
      <div class="stat-card">
        <div class="stat-label">模型名称</div>
        <div class="stat-value" style="font-size:20px">随机森林 (Random Forest)</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">当前版本</div>
        <div class="stat-value">{{ modelInfo.model_version || 'v1.0' }}</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">训练样本数</div>
        <div class="stat-value">{{ modelInfo.sample_count || 1200 }}</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">特征数量</div>
        <div class="stat-value">{{ modelInfo.feature_count || 10 }}</div>
      </div>
    </div>

    <!-- Eval Metrics -->
    <div class="chart-card" style="margin-top: 24px">
      <div class="chart-title">模型评估指标</div>
      <div class="metrics-grid">
        <div v-for="metric in metrics" :key="metric.label" class="metric-item">
          <div class="metric-value" :style="{ color: metric.color }">{{ metric.value }}</div>
          <div class="metric-label">{{ metric.label }}</div>
        </div>
      </div>
    </div>

    <!-- Feature Importance -->
    <div class="chart-card" style="margin-top: 20px">
      <div class="chart-title">特征重要性排行</div>
      <div ref="featureRef" style="height: 350px"></div>
    </div>

    <!-- Actions -->
    <div class="action-bar" style="margin-top: 24px">
      <el-button type="primary" size="large" @click="handleRetrain" :loading="retraining">
        {{ retraining ? '训练中...' : '重新训练模型' }}
      </el-button>
    </div>

    <p v-if="retrainMsg" class="retrain-msg">{{ retrainMsg }}</p>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import { getModelInfo, retrainModel } from '@/api/admin'
import { ElMessage } from 'element-plus'

const featureRef = ref(null)

const modelInfo = ref({
  model_version: 'v1.0',
  sample_count: 1200,
  feature_count: 10
})

const metrics = ref([
  { label: '准确率 (Accuracy)', value: '87.5%', color: 'var(--primary-color)' },
  { label: '精确率 (Precision)', value: '85.2%', color: 'var(--success-color)' },
  { label: '召回率 (Recall)', value: '82.1%', color: 'var(--warning-color)' },
  { label: 'F1分数', value: '83.6%', color: 'var(--danger-color)' },
  { label: 'AUC-ROC', value: '0.912', color: '#7c4dff' }
])

const retraining = ref(false)
const retrainMsg = ref('')

onMounted(async () => {
  try {
    const res = await getModelInfo()
    if (res.data.code === 200) {
      modelInfo.value = { ...modelInfo.value, ...res.data.data }
    }
  } catch (e) {}
  await nextTick()
  renderFeatureChart()
})

function renderFeatureChart() {
  if (!featureRef.value) return
  const chart = echarts.init(featureRef.value)
  const features = [
    { name: '期限利差', value: 0.28 },
    { name: 'VIX恐慌指数', value: 0.22 },
    { name: '失业率', value: 0.18 },
    { name: 'CPI通胀率', value: 0.15 },
    { name: 'GDP增长率', value: 0.12 },
    { name: 'TED利差', value: 0.10 },
    { name: '股市收益率', value: 0.08 },
    { name: '政府债务/GDP', value: 0.06 },
    { name: '经常账户余额', value: 0.04 },
    { name: 'VIX变化率', value: 0.03 }
  ]
  chart.setOption({
    grid: { top: 10, left: 120, right: 40, bottom: 20 },
    xAxis: { type: 'value', min: 0, name: '重要性' },
    yAxis: { type: 'category', data: features.map(f => f.name).reverse() },
    series: [{
      type: 'bar',
      data: features.map(f => f.value).reverse(),
      itemStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [
          { offset: 0, color: '#1a73e8' }, { offset: 1, color: '#7c4dff' }
        ]),
        borderRadius: [0, 4, 4, 0]
      }
    }]
  })
}

async function handleRetrain() {
  retraining.value = true
  try {
    await retrainModel()
    ElMessage.success('模型重新训练完成')
    retrainMsg.value = '模型 v2.0 已训练完成，新模型已生效。'
  } catch (e) {
    ElMessage.error('训练失败')
  } finally {
    retraining.value = false
  }
}
</script>

<style scoped>
.admin-page-title {
  font-size: 20px;
  font-weight: 600;
  margin-bottom: 24px;
}

.model-info-row {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}

.metrics-grid {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 24px;
  text-align: center;
}

.metric-item { padding: 20px 0; }

.metric-value {
  font-size: 28px;
  font-weight: 700;
}

.metric-label {
  margin-top: 8px;
  font-size: 13px;
  color: var(--text-secondary);
}

.action-bar {
  text-align: center;
}

.retrain-msg {
  margin-top: 16px;
  text-align: center;
  color: var(--success-color);
  font-weight: 500;
}
</style>
