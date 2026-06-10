<template>
  <div>
    <h2 class="admin-page-title">{{ isEdit ? '编辑知识库文章' : '新建知识库文章' }}</h2>

    <div class="edit-form" v-loading="loadingForm">
      <el-form label-width="100px" label-position="top">
        <el-form-item label="标题">
          <el-input v-model="form.title" placeholder="请输入文章标题" />
        </el-form-item>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="关联危机事件">
              <el-select v-model="form.crisis_event_id" placeholder="选择危机事件（可选）" clearable>
                <el-option
                  v-for="event in crisisEvents"
                  :key="event.id"
                  :label="event.name"
                  :value="event.id"
                />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="文章类型">
              <el-select v-model="form.article_type" placeholder="选择类型">
                <el-option label="成因分析" value="cause" />
                <el-option label="应对措施" value="response" />
                <el-option label="案例研究" value="case_study" />
                <el-option label="时间线梳理" value="timeline" />
                <el-option label="经验教训" value="lesson" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item label="封面图URL">
          <el-input v-model="form.cover_image" placeholder="输入封面图片URL（可选）" />
        </el-form-item>

        <el-form-item label="摘要">
          <el-input v-model="form.summary" type="textarea" :rows="2" placeholder="文章摘要（可选）" />
        </el-form-item>

        <el-form-item label="B站视频BV号（可选）">
          <el-input v-model="form.bv_code" placeholder="如 BV1xx411c7mD，留空则不显示视频区域" />
          <div class="form-hint">在B站视频页面复制BV号粘贴即可，留空则不显示视频区域</div>
        </el-form-item>

        <el-form-item label="详细内容">
          <div class="editor-toolbar">
            <span class="toolbar-hint">支持HTML富文本格式</span>
          </div>
          <el-input
            v-model="form.content"
            type="textarea"
            :rows="18"
            placeholder="输入HTML格式的文章内容..."
          />
        </el-form-item>

        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="是否发布">
              <el-switch v-model="form.is_published" :active-value="1" :inactive-value="0" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="排序权重">
              <el-input-number v-model="form.sort_order" :min="0" :max="9999" />
            </el-form-item>
          </el-col>
        </el-row>

        <div class="form-actions">
          <el-button @click="$router.back()">取消</el-button>
          <el-button type="primary" :loading="saving" @click="handleSave">保存</el-button>
        </div>
      </el-form>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getAdminArticle, createArticle, updateArticle } from '@/api/admin'
import { getCrisisEvents } from '@/api/simulation'
import { ElMessage } from 'element-plus'

const route = useRoute()
const router = useRouter()

const isEdit = computed(() => !!route.params.id)

const crisisEvents = ref([])
const loadingForm = ref(false)
const saving = ref(false)

const form = ref({
  title: '',
  crisis_event_id: null,
  article_type: 'case_study',
  summary: '',
  content: '',
  cover_image: '',
  bv_code: '',
  is_published: 0,
  sort_order: 0
})

onMounted(async () => {
  const eventsRes = await getCrisisEvents()
  if (eventsRes.data.code === 200) {
    crisisEvents.value = eventsRes.data.data
  }

  if (isEdit.value) {
    loadingForm.value = true
    try {
      const res = await getAdminArticle(route.params.id)
      if (res.data.code === 200) {
        const data = res.data.data
        form.value = {
          title: data.title || '',
          crisis_event_id: data.crisis_event?.id || null,
          article_type: data.article_type || 'case_study',
          summary: data.summary || '',
          content: data.content || '',
          cover_image: data.cover_image || '',
          bv_code: data.bv_code || '',
          is_published: data.is_published || 0,
          sort_order: data.sort_order || 0
        }
      }
    } finally {
      loadingForm.value = false
    }
  }
})

async function handleSave() {
  if (!form.value.title) {
    ElMessage.warning('请输入标题')
    return
  }
  saving.value = true
  try {
    // map frontend field names to backend serializer field names
    const payload = {
      title: form.value.title,
      crisis_event: form.value.crisis_event_id || null,
      article_type: form.value.article_type,
      summary: form.value.summary,
      content: form.value.content,
      cover_image: form.value.cover_image,
      bv_code: form.value.bv_code,
      is_published: form.value.is_published,
      sort_order: form.value.sort_order
    }
    if (isEdit.value) {
      await updateArticle(route.params.id, payload)
      ElMessage.success('更新成功')
    } else {
      await createArticle(payload)
      ElMessage.success('创建成功')
    }
    router.push('/admin/layout/knowledge')
  } catch (e) {
    ElMessage.error('保存失败')
  } finally {
    saving.value = false
  }
}
</script>

<style scoped>
.admin-page-title {
  font-size: 20px;
  font-weight: 600;
  margin-bottom: 24px;
}

.edit-form {
  background: var(--card-bg);
  border-radius: var(--radius);
  padding: 32px;
  box-shadow: var(--shadow);
  max-width: 1000px;
}

.editor-toolbar {
  padding: 8px 12px;
  background: #f5f7fa;
  border-radius: 4px 4px 0 0;
  border: 1px solid var(--border-color);
  border-bottom: none;
}

.toolbar-hint { font-size: 12px; color: var(--text-muted); }

.form-hint {
  font-size: 12px;
  color: var(--text-muted);
  margin-top: 4px;
}

.form-actions {
  margin-top: 24px;
  padding-top: 20px;
  border-top: 1px solid var(--border-color);
  display: flex;
  gap: 12px;
  justify-content: flex-end;
}
</style>
