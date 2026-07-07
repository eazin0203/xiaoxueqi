<template>
  <section class="split-grid">
    <article class="data-panel">
      <h2>授权人员管理</h2>
      <table>
        <thead>
          <tr>
            <th>姓名</th>
            <th>身份</th>
            <th>人脸权限</th>
            <th>最近访问</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="person in store.people" :key="person.id">
            <td>{{ person.name }}</td>
            <td>{{ person.role }}</td>
            <td>{{ person.access }}</td>
            <td>{{ person.last }}</td>
          </tr>
        </tbody>
      </table>
    </article>

    <article class="data-panel">
      <h2>门禁测试</h2>
      <div class="access-test">
        <button
          v-for="person in store.people"
          :key="person.id"
          class="face-btn"
          :class="person.access === '授权' ? 'allow' : 'deny'"
          type="button"
          @click="store.recognizeFace(person.name)"
        >
          {{ person.access === '授权' ? '授权人' : '非授权人' }} · {{ person.name }}
        </button>
      </div>

      <div class="access-log">
        <p v-for="log in store.accessLogs" :key="log.id">
          <strong>{{ log.time }}</strong><br />
          {{ log.message }}
        </p>
      </div>
    </article>
  </section>
</template>

<script setup>
import { useSmartHomeStore } from '../stores/smartHome'

const store = useSmartHomeStore()
</script>
