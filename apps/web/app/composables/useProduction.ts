// Produção publicada pelo pipeline (data/production/{commodity}.json). Formato: pipeline/.../faostat/publish.py
// O ano é o mesmo parâmetro da URL (?year=) do comércio; aqui vale a faixa de anos da produção.

export interface CountryProduction {
  ac: number // código de área da FAO (link "verificar")
  t: (number | null)[] // produção (t), alinhada com `years`
  f: string // flag por ano: A oficial, E estimado, I imputado, X externo, M ausente, - sem dado
  ha?: (number | null)[] // área colhida
  y?: (number | null)[] // produtividade (kg/ha)
}
export interface ProductionData {
  commodity: string
  dataset_id: string
  item: { code: string; name: string | null }
  units: Record<string, string>
  years: number[]
  world: (number | null)[]
  countries: Record<string, CountryProduction>
}

const cache = new Map<string, Promise<ProductionData>>()

export function useProduction() {
  const route = useRoute()
  const { baseURL } = useRuntimeConfig().app
  const { index, product } = useTrade()
  const { locale } = useI18n()
  /** Produção é por commodity (o cobre tem dois produtos de comércio e uma só commodity). */
  const commodityName = computed(() => {
    const lang = locale.value === 'en' ? 'en' : 'pt'
    const c = product.value?.commodity
    return (c && index.value?.commodities?.[c]?.[lang]) ?? product.value?.name[lang] ?? ''
  })
  const data = useState<ProductionData | null>('production', () => null)

  const entry = computed(() => index.value?.production?.find((p) => p.commodity === product.value?.commodity))
  const years = computed(() => entry.value?.years ?? [])
  const year = computed(() => {
    const y = Number(route.query.year)
    return years.value.includes(y) ? y : entry.value?.latest
  })
  /** Só os dados da commodity atual (evita mostrar café enquanto a soja carrega). */
  const current = computed(() => (data.value && data.value.commodity === entry.value?.commodity ? data.value : null))
  const yi = computed(() => (current.value && year.value ? current.value.years.indexOf(year.value) : -1))
  const world = computed(() => (yi.value >= 0 ? (current.value!.world[yi.value] ?? undefined) : undefined))

  const ranking = computed(() => {
    const d = current.value
    const i = yi.value
    if (!d || i < 0) return []
    return Object.entries(d.countries)
      .map(([iso3, c]) => ({ iso3, value: c.t[i] ?? 0 }))
      .filter((r) => r.value > 0)
      .sort((a, b) => b.value - a.value)
  })

  function load(commodity: string) {
    if (!cache.has(commodity)) {
      const p = $fetch<ProductionData>(`${baseURL}data/production/${commodity}.json`)
      p.catch(() => cache.delete(commodity))
      cache.set(commodity, p)
    }
    return cache.get(commodity)!
  }

  /** Chamado UMA vez (no layout), e só carrega quando a camada de produção é usada. */
  function startLoader(active: Ref<boolean>) {
    watch(
      [() => entry.value?.commodity, active],
      async ([c, on]) => {
        if (!c || !on) return
        const d = await load(c)
        if (entry.value?.commodity === c) data.value = d
      },
      { immediate: true },
    )
  }

  /** Página do país no FAOSTAT (a FAO não tem link profundo por consulta). */
  function verifyUrl(areaCode: number) {
    return `https://www.fao.org/faostat/en/#country/${areaCode}`
  }

  return { commodityName, entry, years, year, data: current, yi, world, ranking, startLoader, verifyUrl }
}
