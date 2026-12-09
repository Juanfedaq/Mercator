// Produção publicada pelo pipeline (data/production/{id}.json). Formato comum: pipeline/.../production.py
// Uma série por entrada do registry; a série vale para os produtos de comércio listados em `hs`.
// O ano é o mesmo parâmetro da URL (?year=) do comércio; aqui vale a faixa de anos da série.

export interface CountryProduction {
  v: (number | null)[] // produção na unidade da série, alinhada com `years`
  f: string // flag por ano: A oficial, E estimado, I imputado, X externo, M ausente, - sem flag
  ha?: (number | null)[] // área colhida (FAOSTAT)
  y?: (number | null)[] // produtividade, kg/ha (FAOSTAT)
  ac?: number // código de área da FAO (link "verificar")
}
export type ProductionUnit = 't' | 'bbl/d' | 'm3'
export interface ProductionData {
  id: string
  commodity: string
  source: string
  dataset_id: string
  item: { code: string; name: string }
  unit: ProductionUnit
  years: number[]
  world: (number | null)[]
  others?: (number | null)[] // agregado "outros países" da fonte (USGS), fora do mapa
  ds?: string[] // dataset_id por ano, quando cada ano vem de uma edição diferente (USGS)
  countries: Record<string, CountryProduction>
}

const cache = new Map<string, Promise<ProductionData>>()

export function useProduction() {
  const route = useRoute()
  const { baseURL } = useRuntimeConfig().app
  const { index, product } = useTrade()
  const { t, locale } = useI18n()
  const data = useState<ProductionData | null>('production', () => null)

  const entry = computed(() => index.value?.production?.find((p) => p.hs.includes(product.value?.hs ?? '')))
  /** Nome da série: o do registry (ex.: "Cobre de mina") ou o da commodity. */
  const commodityName = computed(() => {
    const lang = locale.value === 'en' ? 'en' : 'pt'
    const c = product.value?.commodity
    return entry.value?.name?.[lang] ?? (c && index.value?.commodities?.[c]?.[lang]) ?? product.value?.name[lang] ?? ''
  })
  const years = computed(() => entry.value?.years ?? [])
  const year = computed(() => {
    const y = Number(route.query.year)
    return years.value.includes(y) ? y : entry.value?.latest
  })
  /** Só os dados da série atual (evita mostrar café enquanto a soja carrega). */
  const current = computed(() => (data.value && data.value.id === entry.value?.id ? data.value : null))
  const yi = computed(() => (current.value && year.value ? current.value.years.indexOf(year.value) : -1))
  const world = computed(() => (yi.value >= 0 ? (current.value!.world[yi.value] ?? undefined) : undefined))
  /** Proveniência do ano exibido (cada edição do USGS é um dataset). */
  const datasetId = computed(() => (yi.value >= 0 ? (current.value?.ds?.[yi.value] ?? current.value?.dataset_id) : current.value?.dataset_id))
  const others = computed(() => (yi.value >= 0 ? (current.value!.others?.[yi.value] ?? undefined) : undefined))
  /** A fonte só nomeia os maiores produtores: país ausente ≠ produção zero (USGS lista só os principais). */
  const partialList = computed(() => !!others.value || current.value?.source === 'usgs-mcs')

  const ranking = computed(() => {
    const d = current.value
    const i = yi.value
    if (!d || i < 0) return []
    return Object.entries(d.countries)
      .map(([iso3, c]) => ({ iso3, value: c.v[i] ?? 0 }))
      .filter((r) => r.value > 0)
      .sort((a, b) => b.value - a.value)
  })

  /** Valor com a unidade da série: "3,4 mi t" · "13,7 mi barris/dia" · "4,1 tri m³". */
  function format(v: number) {
    const unit = current.value?.unit ?? 't'
    if (unit === 't') return formatT(v, locale.value)
    return formatQty(v, t(unit === 'm3' ? 'production.units.m3' : 'production.units.bbld'), locale.value)
  }

  function load(id: string) {
    if (!cache.has(id)) {
      const p = $fetch<ProductionData>(`${baseURL}data/production/${id}.json`)
      p.catch(() => cache.delete(id))
      cache.set(id, p)
    }
    return cache.get(id)!
  }

  /** Chamado UMA vez (no layout), e só carrega quando a produção aparece. */
  function startLoader(active: Ref<boolean>) {
    watch(
      [() => entry.value?.id, active],
      async ([id, on]) => {
        if (!id || !on) return
        const d = await load(id)
        if (entry.value?.id === id) data.value = d
      },
      { immediate: true },
    )
  }

  /** Página do país na fonte, quando existe (o USGS só tem o data release, que é o link padrão). */
  function verifyUrl(iso3: string) {
    const d = current.value
    const c = d?.countries[iso3]
    if (!d || !c) return undefined
    if (d.source === 'faostat' && c.ac) return `https://www.fao.org/faostat/en/#country/${c.ac}`
    if (d.source === 'eia') return `https://www.eia.gov/international/analysis/country/${iso3}`
    return undefined
  }

  return { commodityName, datasetId, entry, years, year, data: current, yi, world, others, partialList, ranking, format, startLoader, verifyUrl }
}
