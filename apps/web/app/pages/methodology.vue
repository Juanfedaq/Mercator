<script setup lang="ts">
const { t } = useI18n()
useHead({ title: () => t('methodology.title') })
</script>

<template>
  <AppPanel>
    <template #eyebrow>Mercator</template>
    <template #title>{{ t('methodology.title') }}</template>

    <p class="lead">{{ t('methodology.lead') }}</p>
    <h2>{{ t('methodology.principles') }}</h2>
    <ul>
      <li>{{ t('methodology.p1') }}</li>
      <li>{{ t('methodology.p2') }}</li>
      <li>{{ t('methodology.p3') }}</li>
    </ul>
    <h2>{{ t('methodology.tradeTitle') }}</h2>
    <ul>
      <li>{{ t('methodology.trade1') }}</li>
      <li>{{ t('methodology.trade2') }}</li>
      <li>{{ t('methodology.trade3') }}</li>
      <li>{{ t('methodology.trade4') }}</li>
    </ul>
    <p class="note">{{ t('methodology.license') }}</p>
    <h2>{{ t('methodology.pricesTitle') }}</h2>
    <ul>
      <li>{{ t('methodology.prices1') }}</li>
      <li>{{ t('methodology.prices2') }}</li>
    </ul>
    <p class="note">{{ t('methodology.prices3') }}</p>
    <h2>{{ t('methodology.mapTitle') }}</h2>
    <p>
      {{ t('methodology.map') }}
      <a href="https://www.naturalearthdata.com/" target="_blank" rel="noopener">Natural Earth ↗</a>
    </p>
  </AppPanel>
</template>

<style scoped>
.lead { margin-top: 0; color: var(--text-primary); }
h2 { margin: 20px 0 8px; font-size: 13px; letter-spacing: 0.08em; text-transform: uppercase; color: var(--text-muted); }
p, li { font-size: 14px; color: var(--text-secondary); }
ul { padding-left: 18px; }
li + li { margin-top: 6px; }
.note { font-size: 12px; color: var(--text-muted); }
a { color: var(--accent); text-decoration: none; }
a:hover { text-decoration: underline; }
</style>
