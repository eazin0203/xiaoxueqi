<template>
  <section class="data-panel">
    <div class="panel-heading">
      <div>
        <h2>历史数据统计</h2>
        <p>按时间间隔检索温度、灯光、门窗状态</p>
      </div>
      <select v-model.number="range" aria-label="历史数据范围">
        <option :value="6">近 6 小时</option>
        <option :value="12">近 12 小时</option>
      </select>
    </div>

    <div class="chart">
      <div
        v-for="row in store.history"
        :key="row.time"
        class="bar"
        :style="{ height: `${Math.round((row.temperature / maxTemp) * 170)}px` }"
      >
        <span>{{ row.temperature }}°</span>
      </div>
    </div>

    <table>
      <thead>
        <tr>
          <th>时间</th>
          <th>温度</th>
          <th>灯光</th>
          <th>门</th>
          <th>窗</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="row in store.history" :key="row.time">
          <td>{{ row.time }}</td>
          <td>{{ row.temperature }}°C</td>
          <td>{{ row.brightness }}%</td>
          <td>{{ row.door }}</td>
          <td>{{ row.window }}</td>
        </tr>
      </tbody>
    </table>
  </section>
</template>

<script setup>
import { computed, ref, watch } from 'vue'
import { useSmartHomeStore } from '../stores/smartHome'

const store = useSmartHomeStore()
const range = ref(12)

const maxTemp = computed(() => Math.max(...store.history.map((row) => row.temperature), 1))

watch(range, (value) => {
  store.loadHistory(value)
})
</script>
