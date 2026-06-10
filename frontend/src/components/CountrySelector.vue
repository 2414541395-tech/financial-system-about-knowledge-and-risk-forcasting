<template>
  <div class="country-selector">
    <div
      v-for="country in countries"
      :key="country.id"
      :class="['country-chip', { active: isSelected(country.id) }]"
      @click="toggle(country.id)"
    >
    <span class="chip-name">{{ country.name }}</span>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  countries: { type: Array, default: () => [] },
  modelValue: { type: Array, default: () => [] }
})

const emit = defineEmits(['update:modelValue'])

function isSelected(id) {
  return props.modelValue.includes(id)
}

function toggle(id) {
  const selected = [...props.modelValue]
  const idx = selected.indexOf(id)
  if (idx >= 0) {
    selected.splice(idx, 1)
  } else {
    selected.push(id)
  }
  emit('update:modelValue', selected)
}
</script>

<style scoped>
.country-selector {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.country-chip {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 14px;
  border: 2px solid var(--border-color);
  border-radius: 20px;
  cursor: pointer;
  transition: var(--transition);
  font-size: 13px;
}

.country-chip:hover {
  border-color: var(--primary-color);
  background: #e8f0fe;
}

.country-chip.active {
  border-color: var(--primary-color);
  background: #e8f0fe;
  font-weight: 500;
}

.chip-flag { font-size: 16px; }
</style>
