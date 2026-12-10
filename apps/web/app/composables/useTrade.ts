// Dados de comércio publicados pelo pipeline (apps/web/public/data). Formato: pipeline/.../comtrade/publish.py
// Estado da visão na URL: ?hs=0901&year=2023&flow=x

export type Flow = 'x' | 'm'
export type Localized = { pt: string; en: string }

export interface Product {
  hs: string
  commodity: string
  group?: string // agriculture | energy | metals (registry)
  name: Localized
  official: string | null
  years: number[]
  defaultYear: number
  coverage: Record<string, number>
}
export interface ProductionEntry {
  id: string
  commodity: string
  hs: string[]
  name?: Localized
  source: string
  years: number[]
  latest: number
}
export interface Dataset { source: string; title: string; retrieved_at: string; public_url: string; citation?: string }
export interface SourceInfo {
  name: string
  publisher: string
  homepage: string
  layer?: 'trade' | 'production' | 'prices'
  kind?: 'primary' | 'derived'
  terms?: string // cc-by-4.0 | cc0-1.0 | public-domain | attribution | unverified (registry/sources.yaml)
}
export interface TradeIndex {
  generated_at: string
  defaultYear: number
  partialThreshold: number
  products: Product[]
  production: ProductionEntry[]
  commodities: Record<string, Localized>
  sources: Record<string, SourceInfo>
  /** séries do Pink Sheet por commodity_id */
  priceSeries?: Record<string, string[]>
  datasets: Record<string, Dataset>
}
export interface CountryTrade {
  /** M49 do país como parceiro (só em estimativa espelho) */
  pc?: number
  /** M49 do reporter; ausente quando o país só tem estimativa espelho */
  rc?: number
  /** fluxo ESTIMADO por dados espelho (ADR 0014): nº de parceiros que reportaram */
  xn?: number
  mn?: number
  x?: [number, number | null]
  m?: [number, number | null]
  xp?: [string, number][]
  mp?: [string, number][]
}
export interface FlowInfo {
  dataset_id: string
  /** soma do que os países reportaram */
  total: number
  reporters: number
  /** estimativa espelho dos países que não reportaram nada no ano (ADR 0014) */
  mirror?: { dataset_ids: string[]; total: number; countries: number }
}
/** total mundial usado nas participações: reportado + estimado */
export function worldTotal(info?: FlowInfo) {
  return (info?.total ?? 0) + (info?.mirror?.total ?? 0)
}
export interface TradeSlice {
  hs: string
  year: number
  flows: Partial<Record<Flow, FlowInfo>>
  countries: Record<string, CountryTrade>
  labels: Record<string, string>
}

const sliceCache = new Map<string, Promise<TradeSlice>>()

export function useTrade() {
  const route = useRoute()
  const router = useRouter()
  const { baseURL } = useRuntimeConfig().app
  const index = useState<TradeIndex | null>('trade-index', () => null)
  const slice = useState<TradeSlice | null>('trade-slice', () => null)

  const product = computed(
    () => index.value?.products.find((p) => p.hs === route.query.hs) ?? index.value?.products[0],
  )
  const year = computed(() => {
    const ys = product.value?.years ?? []
    const y = Number(route.query.year)
    if (ys.includes(y)) return y
    const global = index.value?.defaultYear
    return global && ys.includes(global) ? global : product.value?.defaultYear
  })
  const flow = computed<Flow>(() => (route.query.flow === 'm' ? 'm' : 'x'))

  function set(patch: { hs?: string; year?: number; flow?: Flow }) {
    const q: Record<string, unknown> = { ...route.query }
    if (patch.hs !== undefined) q.hs = patch.hs
    if (patch.year !== undefined) q.year = String(patch.year)
    if (patch.flow !== undefined) q.flow = patch.flow === 'x' ? undefined : patch.flow
    router.replace({ query: q as Record<string, string> })
  }

  function fetchSlice(hs: string, y: number) {
    const key = `${hs}/${y}`
    if (!sliceCache.has(key)) {
      const p = $fetch<TradeSlice>(`${baseURL}data/trade/${key}.json`)
      p.catch(() => sliceCache.delete(key))
      sliceCache.set(key, p)
    }
    return sliceCache.get(key)!
  }

  /** Chamado UMA vez (no layout): carrega índice e fatias conforme a URL muda. */
  function startLoader() {
    onMounted(async () => {
      if (!index.value) index.value = await $fetch<TradeIndex>(`${baseURL}data/index.json`)
    })
    watch(
      [() => product.value?.hs, year],
      async ([hs, y]) => {
        if (!hs || !y) return
        const s = await fetchSlice(hs, y)
        if (product.value?.hs === hs && year.value === y) slice.value = s
        // pré-carrega anos vizinhos: a linha do tempo troca sem espera
        const ys = product.value?.years ?? []
        const i = ys.indexOf(y)
        for (const n of [ys[i - 1], ys[i + 1]]) if (n) fetchSlice(hs, n)
      },
      { immediate: true },
    )
  }

  const ranking = computed(() => {
    const s = slice.value
    if (!s) return []
    const f = flow.value
    return Object.entries(s.countries)
      .filter(([, c]) => c[f])
      .map(([iso3, c]) => ({ iso3, value: c[f]![0], kg: c[f]![1], mirror: c[`${f}n`] }))
      .sort((a, b) => b.value - a.value)
  })

  /**
   * Ano recente ainda incompleto: depois do ano de maior cobertura e abaixo do limiar.
   * Anos antigos com menos países não são "parciais": aquela é a cobertura final deles.
   */
  function isPartial(y: number) {
    const p = product.value
    const thr = index.value?.partialThreshold ?? 0.9
    if (!p) return false
    const entries = Object.entries(p.coverage).map(([k, n]) => [Number(k), n] as const)
    const best = Math.max(...entries.map(([, n]) => n))
    const bestYear = Math.max(...entries.filter(([, n]) => n === best).map(([k]) => k))
    return y > bestYear && (p.coverage[String(y)] ?? 0) < thr * best
  }

  // datasets dos capítulos HS2 ficam no índice do perfil (data/profile/index.json), não no index.json
  const profileIndex = useState<{ datasets: Record<string, Dataset> } | null>('profile-index', () => null)
  function dataset(id?: string) {
    return id ? (index.value?.datasets[id] ?? profileIndex.value?.datasets[id]) : undefined
  }

  /** Link público (sem chave) que retorna exatamente o número de um país. */
  function verifyUrl(datasetId: string | undefined, reporterCode: number) {
    const d = dataset(datasetId)
    return d ? `${d.public_url}&reporterCode=${reporterCode}` : undefined
  }

  /** estimativa espelho: os registros dos PARCEIROS que têm este país como parceiro */
  function verifyMirrorUrl(datasetId: string | undefined, partnerCode: number) {
    const d = dataset(datasetId)
    if (!d) return undefined
    const u = new URL(d.public_url)
    u.searchParams.set('partnerCode', String(partnerCode))
    return u.toString()
  }

  return { index, slice, product, year, flow, set, ranking, dataset, verifyUrl, verifyMirrorUrl, isPartial, startLoader }
}
