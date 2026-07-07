<template>
  <article class="metric-card" :class="accent">
    <div class="metric-label">{{ label }}</div>
    <div class="metric-value">
      <slot name="value">{{ value }}</slot>
    </div>
    <div v-if="$slots.footer" class="metric-footer">
      <slot name="footer" />
    </div>
    <slot />
  </article>
</template>

<script setup>
defineProps({
  label: { type: String, required: true },
  value: { type: [String, Number], default: '' },
  accent: { type: String, default: '' }
})
</script>
