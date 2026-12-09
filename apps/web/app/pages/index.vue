<script setup lang="ts">
const { t } = useI18n()
</script>

<template>
  <section class="intro glass">
    <h1>{{ t('app.tagline') }}</h1>
    <p>{{ t('app.intro') }}</p>
    <p class="hint">{{ t('app.hint') }}</p>
  </section>
</template>

<style scoped>
.intro {
  position: fixed;
  left: 16px;
  bottom: 40px;
  z-index: 10;
  max-width: 380px;
  padding: 18px 20px;
  border-radius: var(--radius-l);
}
h1 { margin: 0 0 6px; font-size: 18px; font-weight: 650; }
p { margin: 0; font-size: 13px; color: var(--text-secondary); }
.hint { margin-top: 10px; color: var(--accent); font-size: 12px; }
@media (max-width: 720px) {
  .intro { left: 8px; right: 8px; bottom: 32px; max-width: none; }
}
</style>
