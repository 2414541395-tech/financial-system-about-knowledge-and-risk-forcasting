<template>
  <div class="timeline-player">
    <div class="tl-info">
      <span class="tl-date">{{ currentDate }}</span>
      <span class="tl-label">{{ currentLabel }}</span>
    </div>
    <div class="tl-controls">
      <el-button circle size="small" @click="prev" :disabled="index <= 0">
        <slot name="prev-icon">◀</slot>
      </el-button>
      <el-button :type="playing ? 'warning' : 'primary'" circle size="small" @click="togglePlay">
        <slot name="play-icon" v-if="playing">⏸</slot>
        <slot name="pause-icon" v-else>▶</slot>
      </el-button>
      <el-button circle size="small" @click="next" :disabled="index >= events.length - 1">
        <slot name="next-icon">▶</slot>
      </el-button>
      <el-radio-group v-model="speed" size="small" style="margin-left:12px">
        <el-radio-button value="1">1x</el-radio-button>
        <el-radio-button value="2">2x</el-radio-button>
        <el-radio-button value="4">4x</el-radio-button>
      </el-radio-group>
    </div>
    <div class="tl-slider">
      <el-slider
        v-model="index"
        :min="0"
        :max="events.length - 1"
        :show-tooltip="false"
        @input="seek"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onUnmounted } from 'vue'

const props = defineProps({
  events: { type: Array, default: () => [] },
  modelValue: { type: Number, default: 0 }
})

const emit = defineEmits(['update:modelValue', 'change'])

const index = ref(props.modelValue)
const playing = ref(false)
const speed = ref('1')
let timer = null

const currentDate = computed(() => props.events[index.value]?.date || '')
const currentLabel = computed(() => props.events[index.value]?.label || '')

watch(() => props.modelValue, v => { index.value = v })

onUnmounted(() => clearInterval(timer))

function togglePlay() {
  playing.value = !playing.value
  if (playing.value) {
    startPlayback()
  } else {
    clearInterval(timer)
  }
}

function startPlayback() {
  clearInterval(timer)
  const interval = 1500 / Number(speed.value)
  timer = setInterval(() => {
    if (index.value < props.events.length - 1) {
      index.value++
      emit('update:modelValue', index.value)
      emit('change', index.value)
    } else {
      playing.value = false
      clearInterval(timer)
    }
  }, interval)
}

function prev() {
  if (index.value > 0) {
    index.value--
    emit('update:modelValue', index.value)
    emit('change', index.value)
  }
}

function next() {
  if (index.value < props.events.length - 1) {
    index.value++
    emit('update:modelValue', index.value)
    emit('change', index.value)
  }
}

function seek(val) {
  index.value = val
  emit('update:modelValue', index.value)
  emit('change', index.value)
}
</script>

<style scoped>
.timeline-player {
  padding: 12px 0;
}

.tl-info {
  display: flex;
  gap: 16px;
  align-items: center;
  margin-bottom: 10px;
}

.tl-date {
  font-size: 16px;
  font-weight: 700;
  color: var(--primary-color);
}

.tl-label { color: var(--text-secondary); }

.tl-controls {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 8px;
}

.tl-slider { padding: 0 8px; }
</style>
