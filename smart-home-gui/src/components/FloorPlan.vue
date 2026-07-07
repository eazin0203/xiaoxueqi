<template>
  <article class="floor-panel">
    <div class="panel-heading">
      <div>
        <h2>房屋状态</h2>
        <p>门窗、灯光与风扇联动视图</p>
      </div>
    </div>
    <div class="floor-plan">
      <div class="room living-room">
        <span>客厅</span>
        <i class="device light-device" :style="{ opacity: lightOpacity }"></i>
        <i class="device window-device" :class="{ active: state.windowOpen }"></i>
      </div>
      <div class="room entry-room">
        <span>入口</span>
        <i class="device door-device" :class="{ open: state.doorOpen }"></i>
      </div>
      <div class="room bedroom-room">
        <span>卧室</span>
        <i class="device fan-device" :class="{ active: state.fanOn }"></i>
      </div>
    </div>
  </article>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  state: { type: Object, required: true }
})

const lightOpacity = computed(() => {
  if (!props.state.lightOn) return 0.18
  return Math.max(props.state.brightness / 100, 0.22)
})
</script>
