<script setup lang="ts">
import type { PriceSeries } from '~/composables/usePrices'
// Camada Preços = painel sobre o mapa (o preço de referência é mundial: não há o que escolher no mapa).
// Destaque (commodity do ?hs) + grade com todas as commodities. Filtros na URL: ?group= e ?range=.
const { t, locale } = useI18n()
const route = useRoute()
const router = useRouter()
const { index, product, set } = useTrade()
const { prices, load, yearAverage, latest } = usePrices()
onMounted(load)
const lang = computed(() => (locale.value === 'en' ? 'en' : 'pt'))

type Range = '1y' | '5y' | 'all'
const RANGES: Range[] = ['1y', '5y', 'all']
const GROUPS = ['all', 'agriculture', 'energy', 'metals'] as const
const range = computed<Range>(() => (RANGES.includes(route.query.range as Range) ? (route.query.range as Range) : '5y'))
const group = computed(() => (GROUPS.includes(route.query.group as never) ? (route.query.group as string) : 'all'))
function setQuery(k: 'range' | 'group', v: string, dflt: string) {
  router.replace({ query: { ...route.query, [k]: v === dflt ? undefined : v } })
}

/** corta as séries no período escolhido (meses a partir do último ponto) */
function clip(s: PriceSeries): PriceSeries {
  if (range.value === 'all') return s
  const n = range.value === '1y' ? 13 : 61
  return { ...s, points: s.points.slice(-n) }
}

const groupOf = computed(() => new Map((index.value?.products ?? []).map((p) => [p.commodity, p.group ?? 'other'])))
const firstHs = computed(() => {
  const m = new Map<string, string>()
  for (const p of index.value?.products ?? []) if (!m.has(p.commodity)) m.set(p.commodity, p.hs)
  return m
})

const tiles = computed(() => {
  const all = prices.value?.series ?? []
  const ids = [...new Set(all.map((s) => s.commodity))]
  return ids
    .filter((c) => group.value === 'all' || groupOf.value.get(c) === group.value)
    .map((c) => {
      const series = all.filter((s) => s.commodity === c)
      const main = series[0]!
      return {
        commodity: c,
        name: index.value?.commodities?.[c]?.[lang.value] ?? c,
        main,
        count: series.length,
        last: latest(main),
        spark: spark(clip(main).points),
      }
    })
    .sort((a, b) => a.name.localeCompare(b.name, locale.value))
})

// ---- destaque ----
const featuredId = computed(() => product.value?.commodity)
const featured = computed(() => (prices.value?.series ?? []).filter((s) => s.commodity === featuredId.value))
const fMain = computed(() => featured.value[0])
const fLast = computed(() => (fMain.value ? latest(fMain.value) : undefined))
const fUnit = computed(() => (fMain.value ? t(`unit.${fMain.value.unit}`) : ''))
const lastFullYear = computed(() => {
  const ym = fMain.value?.points.at(-1)?.[0]
  if (!ym) return undefined
  const [y, m] = ym.split('-').map(Number)
  return m === 12 ? y : y! - 1
})
const fAvg = computed(() => (fMain.value && lastFullYear.value ? yearAverage(fMain.value, lastFullYear.value) : undefined))
const fName = computed(() => (featuredId.value ? index.value?.commodities?.[featuredId.value]?.[lang.value] : undefined))

function pick(c: string) {
  const hs = firstHs.value.get(c)
  if (hs) set({ hs })
}

/** minigráfico: polilinha normalizada 100×32 */
function spark(points: [string, number][]) {
  if (points.length < 2) return ''
  const vs = points.map(([, v]) => v)
  const lo = Math.min(...vs)
  const hi = Math.max(...vs)
  const k = hi > lo ? 28 / (hi - lo) : 0
  return vs.map((v, i) => `${((i / (vs.length - 1)) * 100).toFixed(1)},${(30 - (v - lo) * k).toFixed(1)}`).join(' ')
}
</script>

<template>
  <section class="dash" :aria-label="t('prices.dashboard')">
    <header class="head">
      <div>
        <p class="eyebrow">{{ t('prices.eyebrow') }}</p>
        <h1>{{ t('prices.dashboard') }}</h1>
      </div>
      <div class="controls">
        <div class="seg" role="group" :aria-label="t('prices.groupLabel')">
          <button
            v-for="g in GROUPS"
            :key="g"
            type="button"
            :aria-pressed="group === g"
            @click="setQuery('group', g, 'all')"
          >{{ g === 'all' ? t('prices.allGroups') : t(`groups.${g}`) }}</button>
        </div>
        <div class="seg" role="group" :aria-label="t('prices.rangeLabel')">
          <button
            v-for="r in RANGES"
            :key="r"
            type="button"
            :aria-pressed="range === r"
            @click="setQuery('range', r, '5y')"
          >{{ t(`prices.range.${r}`) }}</button>
        </div>
      </div>
    </header>

    <div v-if="prices" class="body">
      <article class="featured">
        <template v-if="fMain && fLast">
          <h2>{{ fName }}</h2>
          <p class="big num">{{ formatPrice(fLast.value, locale) }} <small>{{ fUnit }}</small></p>
          <p class="caption num">
            {{ featured.length > 1 ? shortName(fMain.name) : fMain.name }} · {{ formatMonth(fLast.ym, locale) }}
            <template v-if="fLast.change !== undefined">
              · <span class="chg">{{ fLast.change >= 0 ? '▲' : '▼' }} {{ formatChange(fLast.change, locale) }}</span>
              {{ t('prices.yoy') }}
            </template>
          </p>
          <PriceChart :series="featured.map(clip)" :unit-label="fUnit" :height="270" />
          <p v-if="fAvg !== undefined" class="avg num">
            {{ t('prices.yearAvg', { year: lastFullYear }) }}: <strong>{{ formatPrice(fAvg, locale) }}</strong> {{ fUnit }}
          </p>
          <details class="def">
            <summary>{{ t('prices.definition') }}</summary>
            <p v-for="s in featured" :key="s.id" lang="en">{{ s.description }}</p>
          </details>
        </template>
        <p v-else class="empty">{{ t('prices.none') }}</p>
        <SourceLink :dataset-id="prices.dataset_id" />
      </article>

      <ul class="grid">
        <li v-for="tile in tiles" :key="tile.commodity">
          <button
            type="button"
            class="tile"
            :class="{ active: tile.commodity === featuredId }"
            :aria-pressed="tile.commodity === featuredId"
            @click="pick(tile.commodity)"
          >
            <span class="t-name">{{ tile.name }}</span>
            <span class="t-series">
              {{ tile.count > 1 ? shortName(tile.main.name) : tile.main.name }}
              <template v-if="tile.count > 1"> · {{ t('prices.more', tile.count - 1) }}</template>
            </span>
            <span v-if="tile.last" class="t-value num">
              {{ formatPrice(tile.last.value, locale) }} <small>{{ t(`unit.${tile.main.unit}`) }}</small>
            </span>
            <span v-if="tile.last?.change !== undefined" class="t-chg num">
              {{ tile.last.change >= 0 ? '▲' : '▼' }} {{ formatChange(tile.last.change, locale) }} {{ t('prices.yoy') }}
            </span>
            <svg class="spark" viewBox="0 0 100 32" preserveAspectRatio="none" aria-hidden="true">
              <polyline :points="tile.spark" />
            </svg>
          </button>
        </li>
      </ul>
    </div>
    <div v-else class="loading"><div class="sk" /><div class="sk" /><div class="sk" /></div>
  </section>
</template>

<style scoped>
.dash {
  position: fixed;
  z-index: 10;
  top: calc(16px + var(--bar-height) + 16px);
  left: 16px;
  right: 16px;
  bottom: 16px;
  display: flex;
  flex-direction: column;
  border-radius: var(--radius-l);
  background: rgb(15 19 27 / 0.82);
  box-shadow: var(--shadow-float);
  overflow: hidden;
}
.head {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-end;
  justify-content: space-between;
  gap: 12px 24px;
  padding: 18px 20px 14px;
  border-bottom: 1px solid var(--border);
}
.eyebrow {
  margin: 0 0 2px;
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: var(--text-muted);
}
h1 { margin: 0; font-size: 20px; font-weight: 650; }
.controls { display: flex; flex-wrap: wrap; gap: 8px; }
.seg {
  display: flex;
  padding: 3px;
  border-radius: var(--radius-m);
  background: var(--surface-2);
  box-shadow: inset 0 0 0 1px var(--border);
}
.seg button {
  padding: 6px 12px;
  border: 0;
  border-radius: var(--radius-s);
  background: none;
  color: var(--text-secondary);
  font: inherit;
  font-size: 13px;
  cursor: pointer;
  transition: background var(--dur-fast) var(--ease-out), color var(--dur-fast) var(--ease-out);
}
.seg button:hover { color: var(--text-primary); }
.seg button[aria-pressed='true'] { background: var(--surface-3); color: var(--accent); }

.body {
  flex: 1;
  min-height: 0;
  display: grid;
  grid-template-columns: minmax(340px, 420px) 1fr;
  gap: 16px;
  padding: 16px 20px 20px;
  overflow: hidden;
}
.featured {
  overflow-y: auto;
  padding: 16px;
  border-radius: var(--radius-m);
  background: var(--surface-1);
  box-shadow: inset 0 0 0 1px var(--border);
  scrollbar-width: thin;
}
h2 { margin: 0; font-size: 18px; font-weight: 650; }
.big { margin: 10px 0 0; font-size: 30px; font-weight: 700; letter-spacing: -0.01em; }
.big small { font-size: 13px; font-weight: 500; color: var(--text-muted); }
.caption { margin: 2px 0 12px; font-size: 13px; color: var(--text-secondary); }
.chg { color: var(--text-primary); }
.avg { margin: 10px 0 0; font-size: 13px; color: var(--text-secondary); }
.avg strong { color: var(--text-primary); }
.def { margin: 10px 0; font-size: 12px; color: var(--text-muted); }
.def summary { cursor: pointer; color: var(--text-secondary); }
.empty { color: var(--text-muted); }

.grid {
  list-style: none;
  margin: 0;
  padding: 0 4px 0 0;
  overflow-y: auto;
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  grid-auto-rows: min-content;
  gap: 10px;
  scrollbar-width: thin;
}
.tile {
  width: 100%;
  display: grid;
  grid-template-columns: 1fr;
  gap: 2px;
  padding: 12px 12px 8px;
  text-align: left;
  border: 0;
  border-radius: var(--radius-m);
  background: var(--surface-1);
  box-shadow: inset 0 0 0 1px var(--border);
  color: inherit;
  font: inherit;
  cursor: pointer;
  transition: box-shadow var(--dur-fast) var(--ease-out), background var(--dur-fast) var(--ease-out);
}
.tile:hover { background: var(--surface-2); }
.tile.active { box-shadow: inset 0 0 0 1.5px var(--accent); }
.t-name { font-size: 14px; font-weight: 600; color: var(--text-primary); }
.t-series { font-size: 11px; color: var(--text-muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.t-value { margin-top: 6px; font-size: 17px; font-weight: 650; color: var(--text-primary); }
.t-value small { font-size: 11px; font-weight: 500; color: var(--text-muted); }
.t-chg { font-size: 12px; color: var(--text-secondary); }
.spark { width: 100%; height: 32px; margin-top: 6px; overflow: visible; }
.spark polyline {
  fill: none;
  stroke: var(--series-1);
  stroke-width: 1.5;
  stroke-linejoin: round;
  vector-effect: non-scaling-stroke;
}
.loading { padding: 20px; display: grid; gap: 10px; }
.sk { height: 60px; border-radius: var(--radius-m); background: var(--surface-2); }

@media (max-width: 719px) {
  .dash { left: 8px; right: 8px; bottom: 8px; top: calc(16px + var(--bar-height) + 8px); }
  .head { padding: 14px 14px 10px; }
  .body { display: block; overflow-y: auto; padding: 12px 14px 16px; }
  .featured { overflow: visible; margin-bottom: 12px; }
  .grid { overflow: visible; grid-template-columns: repeat(2, minmax(0, 1fr)); padding: 0; }
  .seg button { padding: 6px 9px; }
}
</style>
