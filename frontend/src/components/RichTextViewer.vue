<template>
  <div class="rich-text-viewer" v-html="content"></div>
</template>

<script setup>
defineProps({
  content: {
    type: String,
    default: ''
  }
})
</script>

<style scoped>
.rich-text-viewer :deep(h2) {
  font-size: 20px;
  margin: 24px 0 16px;
  padding-bottom: 8px;
  border-bottom: 1px solid #eee;
}

.rich-text-viewer :deep(h3) {
  font-size: 17px;
  margin: 20px 0 12px;
}

.rich-text-viewer :deep(p) {
  margin-bottom: 12px;
  line-height: 1.9;
}

.rich-text-viewer :deep(table) {
  width: 100%;
  border-collapse: collapse;
  margin: 16px 0;
}

.rich-text-viewer :deep(th),
.rich-text-viewer :deep(td) {
  border: 1px solid var(--border-color);
  padding: 10px 14px;
  text-align: left;
}

.rich-text-viewer :deep(th) {
  background: #f5f7fa;
  font-weight: 600;
}

.rich-text-viewer :deep(ul),
.rich-text-viewer :deep(ol) {
  padding-left: 24px;
  margin-bottom: 12px;
}

.rich-text-viewer :deep(li) {
  margin-bottom: 6px;
  line-height: 1.8;
}

.rich-text-viewer :deep(blockquote) {
  border-left: 4px solid var(--primary-color);
  padding: 8px 16px;
  margin: 16px 0;
  background: #f5f7fa;
  color: var(--text-secondary);
}

.rich-text-viewer :deep(img) {
  max-width: 100%;
  border-radius: 4px;
  margin: 12px 0;
}
</style>
