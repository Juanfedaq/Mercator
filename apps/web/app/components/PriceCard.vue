<script setup lang="ts">
// Camada Preços: preço internacional de referência do produto selecionado (Pink Sheet).
const { t, locale } = useI18n()
const { index, product, year } = useTrade()
const { prices, series, load, yearAverage, latest } = usePrices()
onMounted(load)
const lang = computed(() => (locale.value === 'en' ? 'en' : 'pt'))
// o preço é da commodity (ex.: gás natural), não do produto de comércio (GNL)
const title = computed(() => {
  const c = product.value?.commodity
  return (c && index.value?.commodities?.[c]?.[lang.value]) ?? product.value?.name[lang.value]
})

const main = computed(() => series.value[0])
const unitLabel = computed(() => (main.value ? t(`unit.${main.value.unit}`) : ''))
const last = computed(() => (main.value ? latest(main.value) : undefined))
const lastValue = useTween(() => last.value?.value ?? 0)
const avg = computed(() => (main.value && year.value ? yearAverage(main.value, year.value) : undefined))
</script>

<template>
  <section class="card glass" :aria-label="t('prices.label')">
    <template v-if="prices && product && main && last">
      <p class="eyebrow">{{ t('prices.eyebrow') }}</p>
      <h1>{{ title }}</h1>

      <p class="big num">
        {{ formatPrice(lastValue, locale) }} <small>{{ unitLabel }}</small>
      </p>
      <p class="caption num">
        {{ series.length > 1 ? shortName(main.name) : main.name }} · {{ formatMonth(last.ym, locale) }}
        <template v-if="last.change !== undefined">
          · <span class="chg">{{ last.change >= 0 ? '▲' : '▼' }} {{ formatChange(last.change, locale) }}</span>
          {{ t('prices.yoy') }}
        </template>
      </p>

      <PriceChart :series="series" :highlight-year="year" :unit-label="unitLabel" :height="190" />

      <p v-if="avg !== undefined" class="avg num">
        {{ t('prices.yearAvg', { year }) }}: <strong>{{ formatPrice(avg, locale) }}</strong> {{ unitLabel }}
      </p>

      <details class="def">
        <summary>{{ t('prices.definition') }}</summary>
        <p v-for="s in series" :key="s.id" lang="en">{{ s.description }}</p>
      </details>

      <SourceLink :dataset-id="prices.dataset_id" />
    </template>

    <p v-else-if="prices && product" class="empty">{{ t('prices.none') }}</p>
    <div v-else class="loading"><div class="sk sk-1" /><div class="sk sk-2" /><div class="sk sk-3" /></div>
  </section>
</template>

<style scoped>
.card {
  position: fixed;
  z-index: 10;
  top: calc(16px + var(--bar-height) + 16px);
  left: 16px;
  width: 360px;
  max-height: calc(100vh - 16px - var(--bar-height) - 16px - var(--dock-clearance));
  overflow-y: auto;
  padding: 18px 18px 14px;
  border-radius: var(--radius-l);
  scrollbar-width: thin;
}
.eyebrow {
  margin: 0 0 2px;
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: var(--text-muted);
}
h1 { margin: 0; font-size: 18px; font-weight: 650; }
.big { margin: 12px 0 0; font-size: 30px; font-weight: 700; letter-spacing: -0.01em; }
.big small { font-size: 13px; font-weight: 500; color: var(--text-muted); }
.caption { margin: 0 0 12px; font-size: 12px; color: var(--text-secondary); }
.chg { color: var(--text-primary); font-weight: 600; }
.avg { margin: 8px 0 0; font-size: 12px; color: var(--text-secondary); }
.avg strong { color: var(--text-primary); }
.def { margin-top: 10px; font-size: 12px; color: var(--text-muted); }
.def summary { cursor: pointer; color: var(--text-secondary); transition: color var(--dur-fast); }
.def summary:hover { color: var(--text-primary); }
.def p { margin: 6px 0 0; line-height: 1.45; }
.empty { margin: 0; color: var(--text-secondary); }
.loading { display: grid; gap: 10px; }
.sk { border-radius: var(--radius-s); background: linear-gradient(90deg, var(--surface-2), var(--surface-3), var(--surface-2)); background-size: 200% 100%; animation: shimmer 1.4s linear infinite; }
.sk-1 { height: 14px; width: 40%; } .sk-2 { height: 32px; width: 70%; } .sk-3 { height: 190px; }
@keyframes shimmer { to { background-position: -200% 0; } }

@media (max-width: 719px) {
  .card { width: auto; right: 8px; left: 8px; top: calc(16px + var(--bar-height) + 8px); padding: 12px 14px; max-height: 46vh; }
  .def { display: none; }
}
</style>
