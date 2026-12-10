<script setup lang="ts">
// Visão mundial do produto/ano/fluxo atual: total, maiores países e legenda do mapa.
const props = defineProps<{ breaks: number[] }>()
const { t, locale } = useI18n()
const localePath = useLocalePath()
const route = useRoute()
const countryName = useCountryName()
const { slice, product, year, flow, ranking, isPartial } = useTrade()
const lang = computed(() => (locale.value === 'en' ? 'en' : 'pt'))

const info = computed(() => slice.value?.flows[flow.value])
// total mundial = reportado + estimado (dados espelho, ADR 0014); a legenda abaixo separa os dois
const total = useTween(() => worldTotal(info.value), 700)
const mirror = computed(() => info.value?.mirror)
const hatchSwatch = computed(
  () => `repeating-linear-gradient(45deg, var(--hatch-dark) 0 1.4px, var(--hatch-light) 1.4px 2.6px, transparent 2.6px 5px), ${SEQ_TRADE[4]}`,
)
const top = computed(() => ranking.value.slice(0, 5))
const max = computed(() => top.value[0]?.value ?? 1)

const legend = computed(() => {
  const b = props.breaks
  return rampFor(SEQ_TRADE, b.length + 1).map((color, i) => ({
    color,
    label: i === 0 ? `< ${formatUSD(b[0] ?? 0, locale.value)}` : `≥ ${formatUSD(b[i - 1]!, locale.value)}`,
  }))
})
</script>

<template>
  <section class="card glass" :aria-label="t('insight.label')">
    <template v-if="slice && product && info">
      <p class="eyebrow">{{ t(`flow.${flow}`) }} · <span class="num">{{ year }}</span></p>
      <h1>{{ product.name[lang] }} <span class="mono hs">HS {{ product.hs }}</span></h1>

      <p class="total num">{{ formatUSD(total, locale) }}</p>
      <p class="caption">
        {{ t('insight.sumOf', { n: info.reporters }) }}
        <template v-if="mirror">
          <br>{{ t('insight.mirrorOf', { n: mirror.countries, value: formatUSD(mirror.total, locale) }, mirror.countries) }}
        </template>
      </p>
      <p v-if="year && isPartial(year)" class="partial" role="note">
        <span aria-hidden="true">⚠</span> {{ t('insight.partial') }}
      </p>

      <ol class="top">
        <li v-for="(r, i) in top" :key="r.iso3" :style="{ '--i': i }">
          <NuxtLink :to="localePath({ name: 'country-iso3', params: { iso3: r.iso3 }, query: route.query })">
            <span class="rank num">{{ i + 1 }}</span>
            <span class="name">{{ countryName(r.iso3, slice.labels[r.iso3] ?? r.iso3) }}</span>
            <span class="value num"><span v-if="r.mirror" :title="t('mirror.tip')">≈ </span>{{ formatShare(r.value, worldTotal(info), locale) }}</span>
            <span class="bar" :style="{ '--w': r.value / max }" aria-hidden="true" />
          </NuxtLink>
        </li>
      </ol>

      <div class="legend" :aria-label="t('insight.legend')">
        <div v-for="l in legend" :key="l.color" class="swatch">
          <span :style="{ background: l.color }" />
          <small class="num">{{ l.label }}</small>
        </div>
        <div v-if="mirror" class="swatch">
          <span :style="{ background: hatchSwatch }" />
          <small>{{ t('insight.legendMirror') }}</small>
        </div>
        <div class="swatch">
          <span class="nodata" />
          <small>{{ t('insight.noData') }}</small>
        </div>
      </div>

      <SourceLink :dataset-id="info.dataset_id" />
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
.hs { font-size: 11px; font-weight: 400; color: var(--text-muted); }
.total { margin: 12px 0 0; font-size: 30px; font-weight: 700; letter-spacing: -0.01em; }
.caption { margin: 0 0 12px; font-size: 12px; color: var(--text-muted); }

.partial {
  margin: -4px 0 12px;
  padding: 6px 8px;
  border-radius: var(--radius-s);
  font-size: 12px;
  color: var(--text-primary);
  background: rgb(251 179 21 / 0.1);
  box-shadow: inset 0 0 0 1px rgb(251 179 21 / 0.35);
}
.partial span { color: var(--status-warning); }
.top { list-style: none; margin: 0; padding: 0; }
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
  background: var(--series-1);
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
  .top, .legend, .caption { display: none; }
  .total { margin-top: 4px; font-size: 22px; }
}
</style>
