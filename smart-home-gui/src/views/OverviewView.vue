<template>
  <section>
    <div class="status-grid">
      <MetricCard label="室内温度" accent="temperature">
        <template #value>
          {{ store.dashboard.temperature.toFixed(1) }}<small>°C</small>
        </template>
        <template #footer>
          <span>{{ store.fanText }}</span>
          <label class="switch">
            <input type="checkbox" :checked="store.dashboard.fanOn" @change="store.toggleFan()" />
            <span></span>
          </label>
        </template>
      </MetricCard>

      <MetricCard label="门禁状态">
        <template #value>{{ store.doorText }}</template>
        <template #footer>
          <span>{{ store.dashboard.lastAccess }}</span>
          <button class="small-btn" type="button" @click="store.toggleDoor()">
            {{ store.dashboard.doorOpen ? '上锁' : '开门' }}
          </button>
        </template>
      </MetricCard>

      <MetricCard label="灯光亮度">
        <template #value>
          {{ store.dashboard.brightness }}<small>%</small>
        </template>
        <input
          class="range"
          type="range"
          min="0"
          max="100"
          :value="store.dashboard.brightness"
          @input="store.setBrightness($event.target.value)"
        />
      </MetricCard>

      <MetricCard label="门窗检测">
        <div class="sensor-list">
          <span><b>{{ store.dashboard.doorOpen ? '开' : '关' }}</b> 入户门</span>
          <span><b>{{ store.dashboard.windowOpen ? '开' : '关' }}</b> 客厅窗</span>
          <span><b>{{ store.dashboard.balconyOpen ? '开' : '关' }}</b> 阳台门</span>
        </div>
      </MetricCard>
    </div>

    <div class="main-grid">
      <CameraPanel :camera="store.dashboard.camera" @lamp-detected="store.detectLampAndTurnOn()" />
      <FloorPlan :state="store.dashboard" />
    </div>
  </section>
</template>

<script setup>
import MetricCard from '../components/MetricCard.vue'
import CameraPanel from '../components/CameraPanel.vue'
import FloorPlan from '../components/FloorPlan.vue'
import { useSmartHomeStore } from '../stores/smartHome'

const store = useSmartHomeStore()
</script>
