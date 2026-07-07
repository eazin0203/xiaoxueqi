<template>
  <main class="app-shell">
    <aside class="sidebar" aria-label="系统导航">
      <RouterLink class="brand" to="/">
        <span class="brand-mark" aria-hidden="true">H</span>
        <span>
          <strong>智能家居</strong>
          <small>安全与舒适控制中心</small>
        </span>
      </RouterLink>

      <nav class="nav-tabs" aria-label="页面模块">
        <RouterLink v-for="item in navItems" :key="item.to" :to="item.to" class="nav-tab">
          <span>{{ item.label }}</span>
        </RouterLink>
      </nav>

      <div class="system-card">
        <span class="status-dot" :class="{ warn: !store.isOnline }"></span>
        <div>
          <strong>{{ store.isOnline ? '系统在线' : '等待后端' }}</strong>
          <p>最近同步 {{ store.syncTime }}</p>
        </div>
      </div>
    </aside>

    <section class="content">
      <header class="topbar">
        <div>
          <p class="eyebrow">Vue 3 SPA · REST API</p>
          <h1>{{ route.meta.title || '家庭实时监测与远程控制' }}</h1>
        </div>
        <div class="quick-actions">
          <button class="primary-btn" type="button" @click="store.simulateFaceRecognition()">
            模拟人脸识别
          </button>
          <button class="ghost-btn" type="button" @click="store.captureSnapshot()">
            保存照片
          </button>
        </div>
      </header>

      <RouterView />
    </section>
  </main>
</template>

<script setup>
import { RouterLink, RouterView, useRoute } from 'vue-router'
import { useSmartHomeStore } from './stores/smartHome'

const route = useRoute()
const store = useSmartHomeStore()

const navItems = [
  { to: '/', label: '总览' },
  { to: '/security', label: '门禁' },
  { to: '/climate', label: '温控' },
  { to: '/history', label: '数据' }
]

store.bootstrap()
</script>
