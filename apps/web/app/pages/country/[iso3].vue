<script setup lang="ts">
definePageMeta({ key: (route) => route.path })

const { t } = useI18n()
const route = useRoute()
const countryName = useCountryName()
const iso3 = computed(() => String(route.params.iso3).toUpperCase())
const name = computed(() => countryName(iso3.value) || t('country.unknown'))
useHead({ title: name })

const sections = [
  { key: 'trade', color: 'var(--series-1)' },
  { key: 'production', color: 'var(--series-2)' },
  { key: 'prices', color: 'var(--series-3)' },
] as const
</script>

<template>
  <AppPanel>
    <template #eyebrow>{{ t('country.eyebrow') }} · <span class="mono">{{ iso3 }}</span></template>
    <template #title>{{ name }}</template>

    <section
      v-for="(s, i) in sections"
      :key="s.key"
      class="card"
      :style="{ '--dot': s.color, '--i': i }"
    >
      <h2><span class="dot" aria-hidden="true" />{{ t(`country.${s.key}`) }}</h2>
      <p>{{ t('country.comingSoon') }}</p>
    </section>
  </AppPanel>
</template>

<style scoped>
.card {
  padding: 14px 16px;
  margin-bottom: 10px;
  border-radius: var(--radius-m);
  background: var(--surface-2);
  box-shadow: inset 0 0 0 1px var(--border);
  animation: rise var(--dur-base) var(--ease-out) both;
  animation-delay: calc(80ms + var(--i) * 60ms);
  transition: box-shadow var(--dur-fast), transform var(--dur-fast) var(--ease-out);
}
.card:hover { box-shadow: inset 0 0 0 1px var(--border-strong); transform: translateY(-1px); }
@keyframes rise { from { opacity: 0; transform: translateY(8px); } }
h2 { display: flex; align-items: center; gap: 8px; margin: 0 0 4px; font-size: 14px; font-weight: 600; }
.dot { width: 8px; height: 8px; border-radius: 50%; background: var(--dot); }
p { margin: 0; font-size: 13px; color: var(--text-muted); }
</style>
