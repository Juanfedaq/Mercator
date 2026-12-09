<script setup lang="ts">
// Fontes e cobertura geradas do índice publicado (registry + manifestos), nunca escritas à mão.
const { t, locale } = useI18n()
const { index } = useTrade()
const lang = computed(() => (locale.value === 'en' ? 'en' : 'pt'))

const sources = computed(() => {
  const idx = index.value
  if (!idx) return []
  return Object.entries(idx.sources).map(([id, s]) => {
    const ds = Object.values(idx.datasets).filter((d) => d.source === id)
    const latest = ds.map((d) => d.retrieved_at).sort().at(-1)
    return { id, ...s, files: ds.length, latest }
  })
})

// códigos do registry têm ponto ("cc-by-4.0"), que o vue-i18n leria como caminho: mapeia para chaves simples
const TERMS: Record<string, string> = {
  'cc-by-4.0': 'ccBy4',
  'cc0-1.0': 'cc0',
  'public-domain': 'publicDomain',
  attribution: 'attribution',
}
const termsKey = (code?: string) => `methodology.terms.${TERMS[code ?? ''] ?? 'unverified'}`

const span = (ys: number[]) => (ys.length ? (ys[0] === ys.at(-1) ? `${ys[0]}` : `${ys[0]}–${ys.at(-1)}`) : '')

const groups = computed(() => {
  const idx = index.value
  if (!idx) return []
  const order = ['agriculture', 'energy', 'metals', 'other']
  const rows = Object.entries(idx.commodities).map(([id, name]) => {
    const trade = idx.products.filter((p) => p.commodity === id)
    const prod = idx.production.filter((p) => p.commodity === id)
    return {
      id,
      name: name[lang.value],
      group: trade[0]?.group ?? 'other',
      trade: trade.length ? `HS ${trade.map((p) => p.hs).join(', ')} · ${span(trade[0]!.years)}` : null,
      production: prod.length
        ? prod.map((p) => `${idx.sources[p.source]?.name ?? p.source} · ${span(p.years)}`).filter((v, i, a) => a.indexOf(v) === i).join('; ')
        : null,
      prices: idx.priceSeries?.[id]?.length ?? 0,
    }
  })
  return order
    .map((g) => ({ g, rows: rows.filter((r) => r.group === g).sort((a, b) => a.name.localeCompare(b.name, locale.value)) }))
    .filter((x) => x.rows.length)
})
</script>

<template>
  <section v-if="index">
    <h2>{{ t('methodology.sourcesTitle') }}</h2>
    <ul class="sources">
      <li v-for="s in sources" :key="s.id">
        <a :href="s.homepage" target="_blank" rel="noopener">{{ s.name }} ↗</a>
        <span class="muted">{{ s.publisher }}</span>
        <span class="meta">
          <template v-if="s.layer">{{ t(`layer.${s.layer}`) }} · </template>
          {{ t(termsKey(s.terms)) }}
          <template v-if="s.latest"> · {{ t('methodology.retrieved', { date: formatDate(s.latest, locale), n: s.files }, s.files) }}</template>
        </span>
      </li>
    </ul>

    <h2>{{ t('methodology.coverageTitle') }}</h2>
    <p class="note">{{ t('methodology.coverageNote') }}</p>
    <div v-for="grp in groups" :key="grp.g" class="group">
      <h3>{{ t(`groups.${grp.g}`) }}</h3>
      <dl>
        <template v-for="r in grp.rows" :key="r.id">
          <dt>{{ r.name }}</dt>
          <dd>
            <span><b>{{ t('layer.trade') }}</b> {{ r.trade ?? '—' }}</span>
            <span><b>{{ t('layer.production') }}</b> {{ r.production ?? '—' }}</span>
            <span><b>{{ t('layer.prices') }}</b> {{ r.prices ? t('methodology.priceSeries', r.prices) : '—' }}</span>
          </dd>
        </template>
      </dl>
    </div>
  </section>
</template>

<style scoped>
h2 { margin: 20px 0 8px; font-size: 13px; letter-spacing: 0.08em; text-transform: uppercase; color: var(--text-muted); }
h3 { margin: 14px 0 6px; font-size: 12px; font-weight: 600; color: var(--text-secondary); }
.sources { list-style: none; padding: 0; margin: 0; }
.sources li { display: flex; flex-direction: column; gap: 2px; padding: 8px 0; border-top: 1px solid var(--border); }
.sources a { color: var(--text-primary); text-decoration: none; font-size: 14px; }
.sources a:hover { color: var(--accent); }
.muted { font-size: 12px; color: var(--text-secondary); }
.meta { font-size: 12px; color: var(--text-muted); }
.note { font-size: 12px; color: var(--text-muted); }
dl { margin: 0; }
dt { margin-top: 8px; font-size: 14px; color: var(--text-primary); }
dd { margin: 2px 0 0; display: flex; flex-direction: column; gap: 1px; font-size: 12px; color: var(--text-secondary); font-variant-numeric: tabular-nums; }
dd b { display: inline-block; min-width: 72px; font-weight: 500; color: var(--text-muted); }
</style>
