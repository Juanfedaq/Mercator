// Séries de preço publicadas pelo pipeline (data/prices.json). Formato: pipeline/.../wb_pinksheet/publish.py

export interface PriceSeries {
  id: string
  name: string
  commodity: string
  unit: string
  description: string | null
  points: [string, number][] // ["2026-11", 95.3]
}
export interface Prices { dataset_id: string; title: string; updated: string; series: PriceSeries[] }

export function usePrices() {
  const { baseURL } = useRuntimeConfig().app
  const prices = useState<Prices | null>('prices', () => null)
  const { product, year } = useTrade()

  async function load() {
    if (!prices.value) prices.value = await $fetch<Prices>(`${baseURL}data/prices.json`)
  }

  const series = computed(() =>
    prices.value?.series.filter((s) => s.commodity === product.value?.commodity) ?? [],
  )

  /** Média anual de uma série (só anos completos de 12 meses). */
  function yearAverage(s: PriceSeries, y: number) {
    const vals = s.points.filter(([ym]) => ym.startsWith(`${y}-`)).map(([, v]) => v)
    return vals.length === 12 ? vals.reduce((a, b) => a + b, 0) / 12 : undefined
  }

  /** Último valor e variação contra o mesmo mês do ano anterior. */
  function latest(s: PriceSeries) {
    const last = s.points.at(-1)
    if (!last) return undefined
    const [y, m] = last[0].split('-')
    const prev = s.points.find(([ym]) => ym === `${Number(y) - 1}-${m}`)
    return { ym: last[0], value: last[1], change: prev ? last[1] / prev[1] - 1 : undefined }
  }

  return { prices, series, year, load, yearAverage, latest }
}

/** Rótulo curto para legenda direta: "Coffee, Arabica" → "Arabica". */
export function shortName(name: string) {
  if (name.startsWith('Liquefied natural gas, ')) return `LNG ${name.split(', ')[1]}`
  const parts = name.split(', ')
  return parts.length > 1 ? parts.slice(1).join(', ').replace(/ spot$/, '') : name
}
