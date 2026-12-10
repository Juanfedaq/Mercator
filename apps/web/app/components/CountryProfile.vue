<script setup lang="ts">
// Perfil do país: TUDO o que exporta/importa no ano, por capítulo HS2, maiores parceiros e evolução.
// Fluxo e ano são os da URL (os mesmos do mapa). Fonte: capítulos do Comtrade; nomes em PT da NCM.
import type { ProfileData } from '~/composables/useProfile'

const props = defineProps<{ iso3: string; name: string }>()
const { t, locale } = useI18n()
const route = useRoute()
const localePath = useLocalePath()
const countryName = useCountryName()
const { year, flow, set, verifyUrl, verifyMirrorUrl } = useTrade()
const { pindex, loadIndex, load } = useProfile()
const lang = computed(() => (locale.value === 'en' ? 'en' : 'pt'))

const prof = ref<ProfileData | null>(null)
onMounted(loadIndex)
watch(
  () => props.iso3,
  async (iso3) => {
    prof.value = null
    if (await loadIndex()) prof.value = await load(iso3)
  },
  { immediate: true },
)

const years = computed(() => pindex.value?.years ?? [])
// ano da URL, se houver perfil dele; senão o mais recente publicado
const y = computed(() => (year.value && years.value.includes(year.value) ? year.value : years.value.at(-1)))
const row = computed(() => (y.value ? prof.value?.[flow.value]?.[String(y.value)] : undefined))
const total = useTween(() => row.value?.t ?? 0)

const SHOWN = 8
const chapters = computed(() => row.value?.c.slice(0, SHOWN) ?? [])
const rest = computed(() => {
  const r = row.value?.c.slice(SHOWN) ?? []
  return { n: r.length, value: r.reduce((a, [, v]) => a + v, 0) }
})
const maxCh = computed(() => chapters.value[0]?.[1] || 1)
const partners = computed(() => row.value?.p.slice(0, 5) ?? [])
const maxP = computed(() => partners.value[0]?.[1] || 1)
const series = computed(() => years.value.map((yr) => prof.value?.[flow.value]?.[String(yr)]?.t ?? null))

function chapterName(c: string) {
  return pindex.value?.chapters[c]?.[lang.value] ?? c
}
function partnerName(code: string) {
  return countryName(code, pindex.value?.labels[code] ?? code)
}
// fonte: o dataset do maior capítulo (o link "verificar" abre exatamente aquele número)
const datasetId = computed(() => {
  const top = row.value?.c[0]?.[0]
  return top && y.value ? pindex.value?.ds[flow.value]?.[String(y.value)]?.[top] : undefined
})
const verify = computed(() => {
  const p = prof.value
  if (!p || !datasetId.value) return undefined
  if (row.value?.n) return p.pc !== undefined ? verifyMirrorUrl(datasetId.value, p.pc) : undefined
  return p.rc !== undefined ? verifyUrl(datasetId.value, p.rc) : undefined
})
</script>

<template>
  <section v-if="pindex && prof" class="profile" :aria-label="t('profile.title')">
    <h2>
      <span class="dot" aria-hidden="true" />{{ t('profile.title') }}
      <small>{{ t('profile.allGoods') }} · <span class="num">{{ y }}</span></small>
    </h2>

    <div class="seg" role="radiogroup" :aria-label="t('dock.flow')">
      <button v-for="f in (['x', 'm'] as const)" :key="f" role="radio" :aria-checked="flow === f"
        :class="{ active: flow === f }" @click="set({ flow: f })">{{ t(`flow.${f}`) }}</button>
    </div>

    <p v-if="pindex.partial" class="note warn" role="note">⚠ {{ t('profile.partial') }}</p>
    <p v-if="year && y !== year" class="note">{{ t('profile.fallback', { from: years[0], to: years.at(-1) }) }}</p>

    <template v-if="row">
      <p class="big num">
        {{ formatUSD(total, locale) }}
        <span v-if="row.n" class="derived">{{ t('mirror.badge') }}</span>
      </p>
      <p class="meta num">{{ t('profile.rank', { rank: row.r }) }}</p>
      <p v-if="row.n" class="mirror-note">
        {{ t(`mirror.explain.${flow}`, { country: name, year: y, n: row.n }, row.n) }}
        <NuxtLink :to="localePath({ name: 'methodology', hash: '#mirror', query: route.query })">{{ t('mirror.how') }}</NuxtLink>
      </p>

      <YearBars
        class="years"
        :years="years"
        :values="series"
        :selected="y"
        :format="(v: number) => formatUSD(v, locale)"
        :label="t('profile.series')"
        :height="64"
        @select="(yr: number) => set({ year: yr })"
      />

      <p class="sub">{{ t('profile.chapters') }}</p>
      <ol class="rows">
        <li v-for="[c, v] in chapters" :key="c" :title="`${c} · ${chapterName(c)}`">
          <span class="rname"><span class="mono code">{{ c }}</span>{{ chapterName(c) }}</span>
          <span class="rval num">{{ formatShare(v, row.t, locale) }}</span>
          <span class="bar" :style="{ '--w': v / maxCh }" aria-hidden="true" />
        </li>
      </ol>
      <p v-if="rest.n" class="more num">{{ t('profile.others', { n: rest.n, value: formatUSD(rest.value, locale) }, rest.n) }}</p>

      <template v-if="partners.length">
        <p class="sub">{{ t(`profile.partners.${flow}`) }}</p>
        <ol class="rows">
          <li v-for="[code, v] in partners" :key="code">
            <NuxtLink v-if="/^[A-Z]{3}$/.test(code)" class="rname plink"
              :to="localePath({ name: 'country-iso3', params: { iso3: code }, query: route.query })">{{ partnerName(code) }}</NuxtLink>
            <span v-else class="rname muted">{{ partnerName(code) }}</span>
            <span class="rval num">{{ formatUSD(v, locale) }}</span>
            <span class="bar" :style="{ '--w': v / maxP }" aria-hidden="true" />
          </li>
        </ol>
      </template>

      <SourceLink :dataset-id="datasetId" :verify-url="verify" />
      <p class="names">
        {{ t('profile.names') }}
        <SourceLink v-if="lang === 'pt'" :dataset-id="pindex.names_dataset_id" />
      </p>
    </template>
    <p v-else class="empty">{{ t('profile.none', { year: y }) }}</p>
  </section>
</template>

<style scoped>
.profile {
  padding: 14px 16px;
  border-radius: var(--radius-m);
  background: var(--surface-2);
  box-shadow: inset 0 0 0 1px var(--border);
  --dot: var(--series-1);
}
h2 { display: flex; align-items: center; flex-wrap: wrap; gap: 8px; margin: 0 0 8px; font-size: 14px; font-weight: 600; }
h2 small { margin-left: auto; font-size: 12px; font-weight: 400; color: var(--text-muted); }
.dot { width: 8px; height: 8px; border-radius: 50%; background: var(--dot); }

.seg { display: inline-flex; gap: 2px; padding: 3px; border-radius: var(--radius-s); background: var(--surface-1); margin-bottom: 8px; }
.seg button {
  border: 0;
  background: none;
  padding: 4px 10px;
  border-radius: 4px;
  font: inherit;
  font-size: 12px;
  color: var(--text-secondary);
  cursor: pointer;
}
.seg button.active { background: var(--surface-3); color: var(--accent); }

.big { margin: 2px 0 0; font-size: 26px; font-weight: 700; letter-spacing: -0.01em; display: flex; align-items: center; gap: 8px; }
.meta { margin: 0; font-size: 12px; color: var(--text-secondary); }
.note { margin: 0 0 8px; font-size: 12px; color: var(--text-muted); }
.note.warn { color: var(--status-warning); }
.years { margin-top: 12px; --bar-color: var(--series-1); }
.sub { margin: 14px 0 4px; font-size: 12px; color: var(--text-muted); }

.rows { list-style: none; margin: 0; padding: 0; }
.rows li {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  grid-template-rows: auto 4px;
  column-gap: 10px;
  row-gap: 3px;
  padding: 5px 0;
}
.rname { font-size: 13px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; text-decoration: none; }
.code { display: inline-block; min-width: 22px; margin-right: 6px; font-size: 11px; color: var(--text-muted); }
.plink { transition: color var(--dur-fast); }
.plink:hover { color: var(--accent); }
.muted { color: var(--text-secondary); }
.rval { font-size: 12px; color: var(--text-secondary); }
.bar {
  grid-column: 1 / 3;
  height: 4px;
  border-radius: 2px;
  background: var(--series-1);
  transform-origin: left;
  transform: scaleX(var(--w));
  transition: transform var(--dur-slow) var(--ease-out);
}
.more { margin: 4px 0 0; font-size: 12px; color: var(--text-muted); }
.names { margin: 6px 0 0; font-size: 11px; color: var(--text-muted); }
.names :deep(.source) { margin: 2px 0 0; }
.derived {
  padding: 1px 6px;
  border-radius: var(--radius-s);
  font-size: 10px;
  font-weight: 400;
  letter-spacing: 0.06em;
  color: var(--text-secondary);
  box-shadow: inset 0 0 0 1px var(--border-strong);
}
.mirror-note { margin: 8px 0 0; font-size: 12px; line-height: 1.45; color: var(--text-secondary); }
.mirror-note a { color: var(--accent); }
.empty { margin: 4px 0 0; font-size: 13px; color: var(--text-muted); }
</style>
