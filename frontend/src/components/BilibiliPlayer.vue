<template>
  <div class="bilibili-player-section" v-if="bvCode && bvCode.length > 0">
    <div class="video-divider">
      <span>📺 视频讲解</span>
    </div>
    <div class="video-container" v-loading="iframeLoading" element-loading-background="rgba(0,0,0,0.8)">
      <transition name="el-fade-in">
        <iframe
          v-show="!iframeLoading"
          :src="`//player.bilibili.com/player.html?bvid=${bvCode}&page=1&high_quality=1&autoplay=0&danmaku=0`"
          scrolling="no"
          border="0"
          frameborder="no"
          framespacing="0"
          allowfullscreen="true"
          class="video-iframe"
          @load="iframeLoading = false"
        />
      </transition>
    </div>
    <p class="video-source">视频来源于B站，仅供学习参考</p>
  </div>
</template>

<script setup>
import { ref } from 'vue'

defineProps({
  bvCode: {
    type: String,
    default: ''
  }
})

const iframeLoading = ref(true)
</script>

<style scoped>
.bilibili-player-section {
  margin: 40px 0;
}

.video-divider {
  display: flex;
  align-items: center;
  margin-bottom: 24px;
  color: #666;
  font-size: 18px;
  font-weight: 500;
}

.video-divider::before,
.video-divider::after {
  content: '';
  flex: 1;
  border-bottom: 1px solid #e4e7ed;
}

.video-divider span {
  margin: 0 20px;
}

.video-container {
  position: relative;
  padding-bottom: 56.25%;
  height: 0;
  overflow: hidden;
  border-radius: 8px;
  box-shadow: 0 2px 16px rgba(0, 0, 0, 0.1);
  background: #000;
}

.video-iframe {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  border: none;
}

.video-source {
  text-align: center;
  color: #999;
  font-size: 13px;
  margin-top: 12px;
}
</style>
