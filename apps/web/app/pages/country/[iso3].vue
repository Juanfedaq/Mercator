<script setup lang="ts">
definePageMeta({ key: (route) => route.path })

const { t, locale } = useI18n()
const route = useRoute()
const localePath = useLocalePath()
const countryName = useCountryName()
const { slice, product, year, verifyUrl } = useTrade()
const lang = computed(() => (locale.value === 'en' ? 'en' : 'pt'))

const iso3 = computed(() => String(route.params.iso3).toUpperCase())
const name = computed(() => countryName(iso3.value) || t('country.unknown'))
useHead({ title: name })

const data = computed(() => slice.value?.countries[iso3.value])

function rankIn(flow: 'x' | 'm') {
  const s = slice.value
  if (!s) return undefined
  const mine = s.countries[iso3.value]?.[flow]?.[0]
  if (!mine) return undefined
  return Object.values(s.countries).filter((c) => (c[flow]?.[0] ?? 0) > mine).length + 1
}

const flows = computed(() =>
  (['x', 'm'] as const).map((f) => {
    const v = data.value?.[f]
    const info = slice.value?.flows[f]
    const partners = data.value?.[`${f}p`] ?? []
    return {
      key: f,
      value: v?.[0],
      kg: v?.[1],
      share: v && info ? formatShare(v[0], info.total, locale.value) : undefined,
      rank: rankIn(f),
      partners,
      max: partners[0]?.[1] ?? 1,
      datasetId: info?.dataset_id,
      verify: data.value ? verifyUrl(info?.dataset_id, data.value.rc) : undefined,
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

    <section class="card" style="--dot: var(--series-1); --i: 0">
      <h2>
        <span class="dot" aria-hidden="true" />{{ t('country.trade') }}
        <small v-if="product">{{ product.name[lang] }} · <span class="num">{{ year }}</span></small>
      </h2>

      <template v-if="slice">
        <div v-for="f in flows" :key="f.key" class="flow">
          <p class="label">{{ t(`flow.${f.key}`) }}</p>
          <template v-if="f.value">
            <p class="big num">{{ formatUSD(tweened[f.key].value, locale) }}</p>
            <p class="meta num">
              {{ t('country.rankShare', { rank: f.rank, share: f.share }) }}
              <template v-if="f.kg"> · {{ formatTonnes(f.kg, locale) }}</template>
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

    <section
      v-for="(s, i) in ['production', 'prices']"
      :key="s"
      class="card"
      :style="{ '--dot': i === 0 ? 'var(--series-2)' : 'var(--series-3)', '--i': i + 1 }"
    >
      <h2><span class="dot" aria-hidden="true" />{{ t(`country.${s}`) }}</h2>
      <p class="empty">{{ t('country.comingSoon') }}</p>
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
