<script setup lang="ts">
// Visão mundial da produção: total oficial da fonte, série anual, maiores produtores e legenda do mapa.
const props = defineProps<{ breaks: number[] }>()
const { t, locale } = useI18n()
const localePath = useLocalePath()
const route = useRoute()
const countryName = useCountryName()
const { product, set } = useTrade()
const { commodityName, datasetId, entry, data, year, world, others, partialList, ranking, format } = useProduction()

const total = useTween(() => world.value ?? 0, 700)
const top = computed(() => ranking.value.slice(0, 5))
const max = computed(() => top.value[0]?.value ?? 1)
const fmt = format

const legend = computed(() => {
  const b = props.breaks
  return rampFor(SEQ_PROD, b.length + 1).map((color, i) => ({
    color,
    label: i === 0 ? `< ${fmt(b[0] ?? 0)}` : `≥ ${fmt(b[i - 1]!)}`,
  }))
})
</script>

<template>
  <section class="card glass" :aria-label="t('production.label')">
    <template v-if="product && !entry">
      <p class="eyebrow">{{ t('production.eyebrow') }}</p>
      <h1>{{ commodityName }}</h1>
      <p class="soon">{{ t('production.soon') }}</p>
    </template>

    <template v-else-if="data && year">
      <p class="eyebrow">{{ t('production.eyebrow') }} · <span class="num">{{ year }}</span></p>
      <h1>{{ commodityName }} <span class="mono code" :title="data.item.name">{{ data.item.code }}</span></h1>
      <p class="def">{{ data.item.name }}</p>

      <p class="total num">{{ fmt(total) }}</p>
      <p class="caption">
        {{ t('production.world', { n: ranking.length }) }}
        <template v-if="others">· {{ t('production.others', { value: fmt(others) }) }}</template>
      </p>

      <YearBars
        :years="data.years"
        :values="data.world"
        :selected="year"
        :format="fmt"
        :label="t('production.series', { from: data.years[0], to: data.years.at(-1) })"
        :height="64"
        @select="(y) => set({ year: y })"
      />

      <ol class="top">
        <li v-for="(r, i) in top" :key="r.iso3" :style="{ '--i': i }">
          <NuxtLink :to="localePath({ name: 'country-iso3', params: { iso3: r.iso3 }, query: route.query })">
            <span class="rank num">{{ i + 1 }}</span>
            <span class="name">{{ countryName(r.iso3, r.iso3) }}</span>
            <span class="value num">{{ world ? formatShare(r.value, world, locale) : fmt(r.value) }}</span>
            <span class="bar" :style="{ '--w': r.value / max }" aria-hidden="true" />
          </NuxtLink>
        </li>
      </ol>

      <div class="legend" :aria-label="t('insight.legend')">
        <div v-for="l in legend" :key="l.color" class="swatch">
          <span :style="{ background: l.color }" />
          <small class="num">{{ l.label }}</small>
        </div>
        <div class="swatch">
          <span class="nodata" />
          <small>{{ partialList ? t('production.notListed') : t('production.none') }}</small>
        </div>
      </div>

      <SourceLink :dataset-id="datasetId" />
    </template>

    <div v-else class="loading">
      <div class="sk sk-1" />
      <div class="sk sk-2" />
      <div class="sk sk-3" />
    </div>
  </section>
</template>

<style scoped>
.card {
  position: fixed;
  z-index: 10;
  top: calc(16px + var(--bar-height) + 16px);
  left: 16px;
  width: 360px;
  max-height: calc(100vh - 16px - var(--bar-height) - 16px - 96px);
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
h1 { margin: 0; font-size: 18px; font-weight: 650; display: flex; align-items: baseline; gap: 8px; }
.code { font-size: 11px; font-weight: 400; color: var(--text-muted); white-space: nowrap; }
.def { margin: 2px 0 0; font-size: 11px; color: var(--text-muted); }
.total { margin: 12px 0 0; font-size: 30px; font-weight: 700; letter-spacing: -0.01em; }
.caption { margin: 0; font-size: 12px; color: var(--text-muted); }
.soon { margin: 10px 0 0; font-size: 13px; color: var(--text-secondary); }

.top { list-style: none; margin: 12px 0 0; padding: 0; }
.top li { animation: rise var(--dur-base) var(--ease-out) both; animation-delay: calc(var(--i) * 40ms); }
@keyframes rise { from { opacity: 0; transform: translateY(6px); } }
.top a {
  display: grid;
  grid-template-columns: 18px 1fr auto;
  grid-template-rows: auto 4px;
  column-gap: 8px;
  row-gap: 3px;
  padding: 6px 8px;
  margin: 0 -8px;
  border-radius: var(--radius-s);
  text-decoration: none;
  transition: background var(--dur-fast);
}
.top a:hover { background: var(--surface-3); }
.rank { font-size: 11px; color: var(--text-muted); align-self: center; }
.name { font-size: 13px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.value { font-size: 12px; color: var(--text-secondary); }
.bar {
  grid-column: 2 / 4;
  height: 4px;
  border-radius: 2px;
  background: var(--series-2);
  transform-origin: left;
  transform: scaleX(var(--w));
  transition: transform var(--dur-slow) var(--ease-out);
}

.legend { display: grid; grid-template-columns: 1fr 1fr; gap: 4px 10px; margin-top: 14px; }
.swatch { display: flex; align-items: center; gap: 6px; }
.swatch span { width: 14px; height: 10px; border-radius: 2px; flex: none; }
.swatch small { font-size: 11px; color: var(--text-secondary); }
.nodata { background: var(--land-empty); box-shadow: inset 0 0 0 1px var(--border-strong); }

.loading { display: grid; gap: 10px; }
.sk {
  border-radius: var(--radius-s);
  background: linear-gradient(90deg, var(--surface-2), var(--surface-3), var(--surface-2));
  background-size: 200% 100%;
  animation: shimmer 1.4s linear infinite;
}
.sk-1 { height: 14px; width: 40%; }
.sk-2 { height: 32px; width: 70%; }
.sk-3 { height: 140px; }
@keyframes shimmer { to { background-position: -200% 0; } }

@media (max-width: 719px) {
  .card { width: auto; right: 8px; left: 8px; top: calc(16px + var(--bar-height) + 8px); padding: 12px 14px; }
  .top, .legend, .caption, .ybars { display: none; }
  .total { margin-top: 4px; font-size: 22px; }
}
</style>
