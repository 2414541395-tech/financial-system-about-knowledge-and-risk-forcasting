<template>
  <div>
    <h2 class="admin-page-title">数据源管理</h2>

    <div class="card-grid">
      <div v-for="source in dataSources" :key="source.key" class="stat-card">
        <div class="source-header">
          <span class="source-name">{{ source.label }}</span>
          <el-tag :type="source.status === 'ok' ? 'success' : 'danger'" size="small">
            {{ source.status === 'ok' ? '正常' : '异常' }}
          </el-tag>
        </div>
        <div class="source-meta">
          <p>数据来源：{{ source.source }}</p>
          <p>最后更新：{{ source.last_update || '未更新' }}</p>
          <p>数据条数：{{ source.count }}</p>
        </div>
        <el-button size="small" @click="fetchSource(source.key)" :loading="fetching[source.key]">
          {{ fetching[source.key] ? '拉取中...' : '拉取数据' }}
        </el-button>
      </div>
    </div>

    <div class="action-bar" style="margin-top: 24px">
      <el-button type="primary" size="large" @click="fetchAllData" :loading="fetchingAll">
        {{ fetchingAll ? '正在拉取所有数据...' : '一键拉取所有数据' }}
      </el-button>
    </div>

    <!-- Logs Table -->
    <div class="chart-card" style="margin-top: 24px">
      <div class="chart-title">数据拉取日志</div>
      <el-table :data="logs" stripe>
        <el-table-column prop="source" label="数据源" width="120" />
        <el-table-column prop="status" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.status === 'success' ? 'success' : 'danger'" size="small">
              {{ row.status === 'success' ? '成功' : '失败' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="message" label="信息" />
        <el-table-column prop="created_at" label="时间" width="180" />
      </el-table>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getDataStatus, fetchAllData as apiFetchAll, fetchDataSource } from '@/api/admin'
import { ElMessage } from 'element-plus'

const dataSources = ref([
  { key: 'macro', label: '宏观经济数据', source: '世界银行', status: 'ok', last_update: '', count: 0 },
  { key: 'market', label: '金融市场数据', source: '雅虎财经', status: 'ok', last_update: '', count: 0 },
  { key: 'rates', label: '利率数据', source: 'FRED', status: 'ok', last_update: '', count: 0 },
  { key: 'vix', label: 'VIX恐慌指数', source: '雅虎财经', status: 'ok', last_update: '', count: 0 }
])

const fetching = ref({})
const fetchingAll = ref(false)
const logs = ref([])

async function refreshStatus() {
  try {
    const res = await getDataStatus()
    if (res.data.code === 200) {
      const d = res.data.data
      const countMap = {
        macro: d.macro_data_count || 0,
        market: d.market_data_count || 0,
        rates: d.interest_rate_count || 0,
        vix: d.market_data_count || 0
      }
      dataSources.value.forEach(s => {
        s.count = countMap[s.key] || 0
        s.status = s.count > 0 ? 'ok' : 'warning'
        s.last_update = d.latest_alert_date || '--'
      })
    }
  } catch (e) {
    console.error(e)
  }
}

onMounted(() => {
  refreshStatus()
})

async function fetchSource(key) {
  fetching.value[key] = true
  try {
    await fetchDataSource(key)
    ElMessage.success('拉取成功')
    refreshStatus()
  } catch (e) {
    ElMessage.error('拉取失败')
  } finally {
    fetching.value[key] = false
  }
}

async function fetchAllData() {
  fetchingAll.value = true
  try {
    await apiFetchAll()
    ElMessage.success('所有数据拉取完成')
    refreshStatus()
  } catch (e) {
    ElMessage.error('拉取失败')
  } finally {
    fetchingAll.value = false
  }
}
</script>

<style scoped>
.admin-page-title {
  font-size: 20px;
  font-weight: 600;
  margin-bottom: 24px;
}

.source-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.source-name { font-size: 16px; font-weight: 600; }

.source-meta {
  margin-bottom: 16px;
}

.source-meta p {
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.8;
}

.action-bar {
  text-align: center;
}
</style>
