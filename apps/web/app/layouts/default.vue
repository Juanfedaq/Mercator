<script setup lang="ts">
// ADR 0008: o mapa vive aqui e nunca desmonta; as páginas são painéis sobre ele.
const route = useRoute()
const localePath = useLocalePath()
const routeBaseName = useRouteBaseName()
const { t, locale } = useI18n()
const layer = useLayer()
const trade = useTrade()
trade.startLoader()
const { slice, flow, ranking } = trade
const prod = useProduction()

const selected = computed(() => {
  const iso3 = route.params.iso3
  return typeof iso3 === 'string' ? iso3.toUpperCase() : undefined
})
const panelOpen = computed(() => routeBaseName(route) !== 'index')
// produção só é baixada quando aparece: na camada de produção ou no painel de um país
prod.startLoader(computed(() => layer.value === 'production' || panelOpen.value))

// ---- coroplético: mesma classificação para o mapa e a legenda ----
const active = computed(() =>
  layer.value === 'trade'
    ? { ranking: ranking.value, ramp: SEQ_TRADE }
    : layer.value === 'production'
      ? { ranking: prod.ranking.value, ramp: SEQ_PROD }
      : { ranking: [], ramp: SEQ_TRADE },
)
const breaks = computed(() => quantileBreaks(active.value.ranking.map((r) => r.value)))
provide('mapBreaks', breaks)
const fills = computed<Record<string, string>>(() => {
  const out: Record<string, string> = {}
  const { ranking: rk, ramp } = active.value
  const colors = rampFor(ramp, breaks.value.length + 1)
  for (const r of rk) out[r.iso3] = colors[classify(r.value, breaks.value)]!
  return out
})
// países com valor estimado (dados espelho, ADR 0014) no fluxo atual: hachura no mapa
const hatched = computed(() =>
  layer.value === 'trade' ? ranking.value.filter((r) => r.mirror).map((r) => r.iso3) : [],
)
const rankOf = computed(() => new Map(active.value.ranking.map((r, i) => [r.iso3, i + 1])))

// arcos: país selecionado ↔ 5 maiores parceiros do fluxo atual (exportação: sai do país; importação: chega)
const arcs = computed(() => {
  const sel = selected.value
  if (layer.value !== 'trade' || !sel) return []
  const partners = (slice.value?.countries[sel]?.[`${flow.value}p`] ?? []).filter(([p]) => /^[A-Z]{3}$/.test(p))
  const max = partners[0]?.[1] || 1
  return partners.map(([p, v]) => ({ from: flow.value === 'x' ? sel : p, to: flow.value === 'x' ? p : sel, w: v / max }))
})

function tip(iso3?: string) {
  if (layer.value === 'production') return prodTip(iso3)
  const s = slice.value
  const info = s?.flows[flow.value]
  const c = iso3 ? s?.countries[iso3]?.[flow.value] : undefined
  if (!s || !info || layer.value !== 'trade') return undefined
  if (!c) return { empty: true as const, label: t('insight.noData') }
  return {
    empty: false as const,
    value: formatUSD(c[0], locale.value),
    share: formatShare(c[0], worldTotal(info), locale.value),
    rank: rankOf.value.get(iso3!),
    mirror: !!s.countries[iso3!]?.[`${flow.value}n`],
  }
}

function prodTip(iso3?: string) {
  const d = prod.data.value
  const i = prod.yi.value
  if (!d || i < 0) return undefined
  const v = iso3 ? d.countries[iso3]?.v[i] : undefined
  if (!v) return { empty: true as const, label: prod.partialList.value ? t('production.notListed') : t('production.none') }
  const w = prod.world.value
  return {
    empty: false as const,
    value: prod.format(v),
    share: w ? formatShare(v, w, locale.value) : '—',
    rank: rankOf.value.get(iso3!),
    mirror: false,
  }
}

// no celular, o painel do país ocupa a parte de baixo: o dock sai de cena
const isMobile = ref(false)
onMounted(() => {
  const mq = matchMedia('(max-width: 719px)')
  isMobile.value = mq.matches
  mq.addEventListener('change', (e) => (isMobile.value = e.matches))
})

// Preço de referência é mundial: ao entrar em Preços com um país aberto, volta para a visão mundial.
// (Os preços continuam no painel do país, acessível pelas outras camadas.)
watch(layer, (l) => {
  if (l === 'prices' && routeBaseName(route) === 'country-iso3') navigateTo(localePath({ name: 'index', query: route.query }))
})

function onSelect(iso3: string) {
  if (layer.value === 'prices') return
  navigateTo(localePath({ name: 'country-iso3', params: { iso3 }, query: route.query }))
}
</script>

<template>
  <div class="shell">
    <WorldMap
      :selected="selected"
      :panel-open="panelOpen"
      :side-card="true"
      :fills="fills"
      :choropleth="layer !== 'prices'"
      :arcs="arcs"
      :backdrop="layer === 'prices'"
      :hatched="hatched"
      @select="onSelect"
    >
      <template #tooltip="{ iso3 }">
        <!-- v-for de 1 item = calcula tip() uma vez por movimento do mouse, não cinco -->
        <template v-for="tp in [tip(iso3)]" :key="iso3">
          <template v-if="tp">
            <p v-if="tp.empty" class="tip-empty">{{ tp.label }}</p>
            <p v-else class="tip-row num">
              <strong>{{ tp.value }}</strong>
              <span>{{ t('tip.share', { share: tp.share }) }} · #{{ tp.rank }}</span>
              <span v-if="tp.mirror" class="tip-mirror">{{ t('mirror.tip') }}</span>
            </p>
          </template>
        </template>
      </template>
    </WorldMap>
    <TopBar />
    <slot />
    <!-- Preços: o painel tem os próprios controles (grupo, período) e ocupa a área do mapa -->
    <DataDock v-show="layer !== 'prices' && (!panelOpen || !isMobile)" />
    <SearchPalette />
  </div>
</template>

<style scoped>
.shell { position: fixed; inset: 0; }
.tip-row { display: flex; flex-direction: column; margin: 4px 0 0; font-size: 12px; color: var(--text-secondary); }
.tip-row strong { font-size: 15px; color: var(--text-primary); }
.tip-mirror { margin-top: 2px; color: var(--text-muted); }
.tip-empty { margin: 4px 0 0; font-size: 12px; color: var(--text-muted); }
</style>
