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

const selected = computed(() => {
  const iso3 = route.params.iso3
  return typeof iso3 === 'string' ? iso3.toUpperCase() : undefined
})
const panelOpen = computed(() => routeBaseName(route) !== 'index')

// ---- coroplético: mesma classificação para o mapa e a legenda ----
const breaks = computed(() => quantileBreaks(ranking.value.map((r) => r.value)))
provide('mapBreaks', breaks)
const fills = computed<Record<string, string>>(() => {
  if (layer.value !== 'trade') return {}
  const out: Record<string, string> = {}
  for (const r of ranking.value) out[r.iso3] = SEQ_TRADE[classify(r.value, breaks.value)]!
  return out
})
const rankOf = computed(() => new Map(ranking.value.map((r, i) => [r.iso3, i + 1])))

function tip(iso3?: string) {
  const s = slice.value
  const info = s?.flows[flow.value]
  const c = iso3 ? s?.countries[iso3]?.[flow.value] : undefined
  if (!s || !info || layer.value !== 'trade') return undefined
  if (!c) return { empty: true as const }
  return {
    empty: false as const,
    value: formatUSD(c[0], locale.value),
    share: formatShare(c[0], info.total, locale.value),
    rank: rankOf.value.get(iso3!),
  }
}

// no celular, o painel do país ocupa a parte de baixo: o dock sai de cena
const isMobile = ref(false)
onMounted(() => {
  const mq = matchMedia('(max-width: 719px)')
  isMobile.value = mq.matches
  mq.addEventListener('change', (e) => (isMobile.value = e.matches))
})

function onSelect(iso3: string) {
  navigateTo(localePath({ name: 'country-iso3', params: { iso3 }, query: route.query }))
}
</script>

<template>
  <div class="shell">
    <WorldMap
      :selected="selected"
      :panel-open="panelOpen"
      :side-card="layer !== 'production'"
      :fills="fills"
      @select="onSelect"
    >
      <template #tooltip="{ iso3 }">
        <template v-if="tip(iso3)">
          <p v-if="tip(iso3)!.empty" class="tip-empty">{{ t('insight.noData') }}</p>
          <p v-else class="tip-row num">
            <strong>{{ tip(iso3)!.value }}</strong>
            <span>{{ t('tip.share', { share: tip(iso3)!.share }) }} · #{{ tip(iso3)!.rank }}</span>
          </p>
        </template>
      </template>
    </WorldMap>
    <TopBar />
    <slot />
    <DataDock v-show="!panelOpen || !isMobile" />
  </div>
</template>

<style scoped>
.shell { position: fixed; inset: 0; }
.tip-row { display: flex; flex-direction: column; margin: 4px 0 0; font-size: 12px; color: var(--text-secondary); }
.tip-row strong { font-size: 15px; color: var(--text-primary); }
.tip-empty { margin: 4px 0 0; font-size: 12px; color: var(--text-muted); }
</style>
