<template>
  <div>
    <div class="page-toolbar">
      <h2 class="admin-page-title">知识库管理</h2>
      <el-button type="primary" @click="$router.push('/admin/layout/knowledge/edit')">
        + 新建文章
      </el-button>
    </div>

    <el-table :data="articles" stripe v-loading="loading">
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="title" label="标题" min-width="200">
        <template #default="{ row }">
          <span class="table-title">{{ row.title }}</span>
        </template>
      </el-table-column>
      <el-table-column prop="article_type_label" label="类型" width="100" />
      <el-table-column label="关联危机事件" width="140">
        <template #default="{ row }">
          <span v-if="row.crisis_event">{{ row.crisis_event.name }}</span>
          <span v-else style="color:var(--text-muted)">无</span>
        </template>
      </el-table-column>
      <el-table-column label="BV号" width="100">
        <template #default="{ row }">
          <el-tag :type="row.has_video ? 'success' : 'info'" size="small">
            {{ row.has_video ? '有' : '无' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="发布" width="70">
        <template #default="{ row }">
          <el-tag :type="row.is_published ? 'success' : 'info'" size="small">
            {{ row.is_published ? '已发布' : '草稿' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="view_count" label="浏览" width="70" />
      <el-table-column prop="update_time" label="更新时间" width="120">
        <template #default="{ row }">
          {{ formatDate(row.update_time) }}
        </template>
      </el-table-column>
      <el-table-column label="操作" width="160" fixed="right">
        <template #default="{ row }">
          <el-button size="small" @click="$router.push(`/admin/layout/knowledge/edit/${row.id}`)">
            编辑
          </el-button>
          <el-button size="small" type="danger" @click="handleDelete(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-pagination
      v-if="total > pageSize"
      v-model:current-page="currentPage"
      :page-size="pageSize"
      :total="total"
      layout="prev, pager, next"
      @current-change="fetchArticles"
    />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getAdminArticles, deleteArticle } from '@/api/admin'
import { ElMessage, ElMessageBox } from 'element-plus'

const articles = ref([])
const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(20)
const total = ref(0)

onMounted(() => fetchArticles())

async function fetchArticles() {
  loading.value = true
  try {
    const res = await getAdminArticles({ page: currentPage.value, page_size: pageSize.value })
    if (res.data.code === 200) {
      articles.value = res.data.data.articles || []
      total.value = res.data.data.total || 0
    }
  } finally {
    loading.value = false
  }
}

async function handleDelete(row) {
  try {
    await ElMessageBox.confirm(`确定要删除「${row.title}」吗？`, '确认删除', {
      type: 'warning'
    })
    await deleteArticle(row.id)
    ElMessage.success('删除成功')
    fetchArticles()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error('删除失败')
  }
}

function formatDate(dateStr) {
  if (!dateStr) return ''
  return new Date(dateStr).toLocaleDateString('zh-CN')
}
</script>

<style scoped>
.admin-page-title {
  font-size: 20px;
  font-weight: 600;
}

.page-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.table-title {
  font-weight: 500;
}
</style>
