<script setup lang="ts">
definePageMeta({ key: (route) => route.path })

const { t, locale } = useI18n()
const route = useRoute()
const localePath = useLocalePath()
const countryName = useCountryName()
const { index, slice, product, year, verifyUrl, verifyMirrorUrl } = useTrade()
const layer = useLayer()
// a seção da camada ativa vem primeiro
const order = (l: string) => (l === layer.value ? 0 : l === 'trade' ? 1 : l === 'prices' ? 2 : 3)
const { prices, series: priceSeries, load: loadPrices, yearAverage } = usePrices()
onMounted(loadPrices)
const priceUnit = computed(() => (priceSeries.value[0] ? t(`unit.${priceSeries.value[0].unit}`) : ''))
const priceAvg = computed(() =>
  priceSeries.value.map((s) => ({ s, avg: year.value ? yearAverage(s, year.value) : undefined })),
)
const lang = computed(() => (locale.value === 'en' ? 'en' : 'pt'))

const iso3 = computed(() => String(route.params.iso3).toUpperCase())
const name = computed(() => countryName(iso3.value) || t('country.unknown'))
useHead({ title: name })

const data = computed(() => slice.value?.countries[iso3.value])

// ---- produção (FAOSTAT, EIA, USGS) ----
const { set } = useTrade()
const prod = useProduction()
const pc = computed(() => prod.data.value?.countries[iso3.value])
const prodNow = computed(() => {
  const c = pc.value
  const i = prod.yi.value
  if (!c || i < 0 || !c.v[i]) return undefined
  const v = c.v[i]!
  const w = prod.world.value
  const rank = prod.ranking.value.findIndex((r) => r.iso3 === iso3.value) + 1
  return {
    value: v,
    share: w ? formatShare(v, w, locale.value) : undefined,
    rank: rank || undefined,
    ha: c.ha?.[i] ?? undefined,
    y: c.y?.[i] ?? undefined,
    flag: c.f[i] ?? '',
  }
})
const prodValue = useTween(() => prodNow.value?.value ?? 0)

function rankIn(flow: 'x' | 'm') {
  const s = slice.value
  if (!s) return undefined
  const mine = s.countries[iso3.value]?.[flow]?.[0]
  if (!mine) return undefined
  return Object.values(s.countries).filter((c) => (c[flow]?.[0] ?? 0) > mine).length + 1
}

const flows = computed(() =>
  (['x', 'm'] as const).map((f) => {
    const d = data.value
    const v = d?.[f]
    const info = slice.value?.flows[f]
    const partners = d?.[`${f}p`] ?? []
    // estimativa espelho (ADR 0014): a fonte é o que os parceiros reportaram
    const mirror = d?.[`${f}n`]
    const datasetId = mirror ? info?.mirror?.dataset_ids[0] : info?.dataset_id
    return {
      key: f,
      value: v?.[0],
      kg: v?.[1],
      share: v && info ? formatShare(v[0], worldTotal(info), locale.value) : undefined,
      rank: rankIn(f),
      partners,
      max: partners[0]?.[1] ?? 1,
      mirror,
      datasetId,
      verify: mirror
        ? d?.pc !== undefined ? verifyMirrorUrl(datasetId, d.pc) : undefined
        : d?.rc !== undefined ? verifyUrl(datasetId, d.rc) : undefined,
    }
  }),
)
const xValue = useTween(() => flows.value[0]?.value ?? 0)
const mValue = useTween(() => flows.value[1]?.value ?? 0)
const tweened = { x: xValue, m: mValue }

function partnerName(code: string) {
  return countryName(code, slice.value?.labels[code] ?? code)
}
</script>

<template>
  <AppPanel>
    <template #eyebrow>{{ t('country.eyebrow') }} · <span class="mono">{{ iso3 }}</span></template>
    <template #title>{{ name }}</template>

    <div class="sections">
    <section class="card" :style="{ '--dot': 'var(--series-1)', '--i': order('trade'), order: order('trade') }">
      <h2>
        <span class="dot" aria-hidden="true" />{{ t('country.trade') }}
        <small v-if="product">{{ product.name[lang] }} · <span class="num">{{ year }}</span></small>
      </h2>

      <template v-if="slice">
        <div v-for="f in flows" :key="f.key" class="flow">
          <p class="label">
            {{ t(`flow.${f.key}`) }}
            <span v-if="f.value && f.mirror" class="derived">{{ t('mirror.badge') }}</span>
          </p>
          <template v-if="f.value">
            <p class="big num">{{ formatUSD(tweened[f.key].value, locale) }}</p>
            <p class="meta num">
              {{ t('country.rankShare', { rank: f.rank, share: f.share }) }}
              <template v-if="f.kg"> · {{ formatTonnes(f.kg, locale) }}</template>
            </p>

            <p v-if="f.mirror" class="mirror-note">
              {{ t(`mirror.explain.${f.key}`, { country: name, year, n: f.mirror }, f.mirror) }}
              <NuxtLink :to="localePath({ name: 'methodology', hash: '#mirror', query: route.query })">{{ t('mirror.how') }}</NuxtLink>
            </p>
            <p v-if="f.partners.length" class="sub">{{ t(`country.partners.${f.key}`) }}</p>
            <ol class="partners">
              <li v-for="[code, v] in f.partners" :key="code">
                <NuxtLink
                  v-if="code.length === 3 && /^[A-Z]+$/.test(code)"
                  :to="localePath({ name: 'country-iso3', params: { iso3: code }, query: route.query })"
                  class="pname"
                >{{ partnerName(code) }}</NuxtLink>
                <span v-else class="pname muted">{{ partnerName(code) }}</span>
                <span class="pval num">{{ formatUSD(v, locale) }}</span>
                <span class="bar" :style="{ '--w': v / f.max }" aria-hidden="true" />
              </li>
            </ol>
            <SourceLink :dataset-id="f.datasetId" :verify-url="f.verify" />
          </template>
          <p v-else class="empty">{{ t('country.noReport', { product: product?.name[lang], year }) }}</p>
        </div>
      </template>
      <div v-else class="sk" />
    </section>

    <!-- tudo o que o país exporta/importa (capítulos HS2), logo depois do produto -->
    <CountryProfile
      :iso3="iso3"
      :name="name"
      class="card"
      :style="{ '--i': order('trade'), order: order('trade') }"
    />

    <section class="card" :style="{ '--dot': 'var(--series-3)', '--i': order('prices'), order: order('prices') }">
      <h2>
        <span class="dot" aria-hidden="true" />{{ t('country.prices') }}
        <small v-if="product">{{ index?.commodities?.[product.commodity]?.[lang] ?? product.name[lang] }}</small>
      </h2>
      <template v-if="prices && priceSeries.length">
        <p class="meta">{{ t('country.priceNote') }}</p>
        <div v-for="{ s, avg } in priceAvg" :key="s.id" class="price-row">
          <span class="label">{{ priceSeries.length > 1 ? shortName(s.name) : s.name }} · <span class="num">{{ year }}</span></span>
          <span class="num"><strong>{{ avg !== undefined ? formatPrice(avg, locale) : '—' }}</strong> {{ priceUnit }}</span>
        </div>
        <PriceChart :series="priceSeries" :highlight-year="year" :unit-label="priceUnit" :height="140" />
        <SourceLink :dataset-id="prices.dataset_id" />
      </template>
      <p v-else-if="prices" class="empty">{{ t('prices.none') }}</p>
      <div v-else class="sk" />
    </section>

    <section class="card" :style="{ '--dot': 'var(--series-2)', '--i': order('production'), order: order('production') }">
      <h2>
        <span class="dot" aria-hidden="true" />{{ t('country.production') }}
        <small v-if="prod.entry.value">{{ prod.commodityName.value }} · <span class="num">{{ prod.year.value }}</span></small>
      </h2>
      <p v-if="!prod.entry.value" class="empty">{{ t('production.soon') }}</p>
      <template v-else-if="prod.data.value">
        <template v-if="prodNow">
          <p class="big num">{{ prod.format(prodValue) }}</p>
          <p class="meta num">
            <template v-if="prodNow.rank && prodNow.share">{{ t('country.rankShare', { rank: prodNow.rank, share: prodNow.share }) }}</template>
            <span v-if="'EIXM'.includes(prodNow.flag) && prodNow.flag" class="flag" :title="t(`production.flags.${prodNow.flag}`)">
              · {{ t(`production.flags.${prodNow.flag}`) }}
            </span>
          </p>
          <dl class="facts">
            <div v-if="prodNow.ha">
              <dt>{{ t('production.area') }}</dt>
              <dd class="num">{{ formatQty(prodNow.ha, 'ha', locale) }}</dd>
            </div>
            <div v-if="prodNow.y">
              <dt>{{ t('production.yield') }}</dt>
              <dd class="num">{{ formatQty(prodNow.y, 'kg/ha', locale, false) }}</dd>
            </div>
          </dl>
        </template>
        <p v-else-if="prod.partialList.value" class="empty">{{ t('production.notListedIn', { year: prod.year.value }) }}</p>
        <p v-else class="empty">{{ t('production.noneIn', { product: prod.commodityName.value, year: prod.year.value }) }}</p>
        <YearBars
          v-if="pc"
          :years="prod.data.value.years"
          :values="pc.v"
          :selected="prod.year.value"
          :format="prod.format"
          :label="t('production.series', { from: prod.data.value.years[0], to: prod.data.value.years.at(-1) })"
          :height="56"
          @select="(y: number) => set({ year: y })"
        />
        <SourceLink :dataset-id="prod.datasetId.value" :verify-url="prod.verifyUrl(iso3)" />
      </template>
      <div v-else class="sk" />
    </section>
    </div>
  </AppPanel>
</template>

<style scoped>
.sections { display: flex; flex-direction: column; gap: 10px; }
.card {
  padding: 14px 16px;
  border-radius: var(--radius-m);
  background: var(--surface-2);
  box-shadow: inset 0 0 0 1px var(--border);
  animation: rise var(--dur-base) var(--ease-out) both;
  animation-delay: calc(80ms + var(--i) * 60ms);
}
@keyframes rise { from { opacity: 0; transform: translateY(8px); } }
h2 { display: flex; align-items: center; flex-wrap: wrap; gap: 8px; margin: 0 0 6px; font-size: 14px; font-weight: 600; }
h2 small { margin-left: auto; font-size: 12px; font-weight: 400; color: var(--text-muted); }
.dot { width: 8px; height: 8px; border-radius: 50%; background: var(--dot); }

.flow + .flow { margin-top: 14px; padding-top: 14px; border-top: 1px solid var(--border); }
.label { margin: 0; font-size: 11px; font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase; color: var(--text-muted); }
.big { margin: 2px 0 0; font-size: 26px; font-weight: 700; letter-spacing: -0.01em; }
.meta { margin: 0; font-size: 12px; color: var(--text-secondary); }
.sub { margin: 12px 0 4px; font-size: 12px; color: var(--text-muted); }

.partners { list-style: none; margin: 0; padding: 0; }
.partners li {
  display: grid;
  grid-template-columns: 1fr auto;
  grid-template-rows: auto 4px;
  row-gap: 3px;
  padding: 5px 0;
}
.pname { font-size: 13px; text-decoration: none; transition: color var(--dur-fast); }
a.pname:hover { color: var(--accent); }
.muted { color: var(--text-secondary); }
.pval { font-size: 12px; color: var(--text-secondary); }
.bar {
  grid-column: 1 / 3;
  height: 4px;
  border-radius: 2px;
  background: var(--series-1);
  transform-origin: left;
  transform: scaleX(var(--w));
  transition: transform var(--dur-slow) var(--ease-out);
}
.flag { color: var(--status-warning); }
.facts { display: flex; gap: 20px; margin: 10px 0 0; }
.facts dt { font-size: 11px; color: var(--text-muted); }
.facts dd { margin: 0; font-size: 14px; font-weight: 600; }
.price-row { display: flex; justify-content: space-between; align-items: baseline; margin: 6px 0; font-size: 13px; }
.price-row .label { font-size: 12px; letter-spacing: 0; text-transform: none; font-weight: 400; color: var(--text-secondary); }
.derived {
  margin-left: 6px;
  padding: 1px 6px;
  border-radius: var(--radius-s);
  font-size: 10px;
  letter-spacing: 0.06em;
  color: var(--text-secondary);
  box-shadow: inset 0 0 0 1px var(--border-strong);
}
.mirror-note { margin: 8px 0 0; font-size: 12px; line-height: 1.45; color: var(--text-secondary); }
.mirror-note a { color: var(--accent); }
.empty { margin: 4px 0 0; font-size: 13px; color: var(--text-muted); }
.sk {
  height: 120px;
  border-radius: var(--radius-s);
  background: linear-gradient(90deg, var(--surface-2), var(--surface-3), var(--surface-2));
  background-size: 200% 100%;
  animation: shimmer 1.4s linear infinite;
}
@keyframes shimmer { to { background-position: -200% 0; } }
</style>
