<template>
  <section class="split-grid">
    <article class="data-panel">
      <h2>温度阈值</h2>
      <div class="control-row">
        <label for="threshold">高温启动风扇阈值</label>
        <strong>{{ store.dashboard.threshold }}°C</strong>
      </div>
      <input
        id="threshold"
        class="range"
        type="range"
        min="24"
        max="38"
        :value="store.dashboard.threshold"
        @input="store.setThreshold($event.target.value)"
      />
      <div class="climate-indicator" :class="{ hot: store.isHot }">
        {{ store.isHot ? '当前温度超过阈值，系统建议自动启动风扇。' : '当前温度正常，风扇保持待机。' }}
      </div>
    </article>

    <article class="data-panel">
      <h2>设备远程控制</h2>
      <div class="remote-controls">
        <button class="control-btn" :class="{ active: store.dashboard.acOn }" type="button" @click="store.toggleAc()">
          空调{{ store.dashboard.acOn ? '开启' : '关闭' }}
        </button>
        <button class="control-btn" :class="{ active: store.dashboard.lightOn }" type="button" @click="store.toggleLight()">
          灯光{{ store.dashboard.lightOn ? '开启' : '关闭' }}
        </button>
        <button class="control-btn" :class="{ active: store.dashboard.windowOpen }" type="button" @click="store.toggleWindow()">
          客厅窗{{ store.dashboard.windowOpen ? '打开' : '关闭' }}
        </button>
      </div>
    </article>
  </section>
</template>

<script setup>
import { useSmartHomeStore } from '../stores/smartHome'

const store = useSmartHomeStore()
</script>
