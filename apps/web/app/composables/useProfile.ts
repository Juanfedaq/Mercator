// Perfil do país: tudo o que exporta/importa por capítulo HS2 (data/profile/). Formato: pipeline/.../comtrade/profile.py
// Baixado só quando um painel de país abre. A proveniência (dataset de cada capítulo × fluxo × ano) vem no índice.
import type { Dataset, Flow, Localized } from './useTrade'

export interface ProfileYear {
  /** total (soma dos capítulos), USD */
  t: number
  /** capítulos em ordem de valor */
  c: [string, number][]
  /** 10 maiores parceiros, todos os capítulos */
  p: [string, number][]
  /** posição no mundo */
  r: number
  /** estimativa espelho (ADR 0014): nº de parceiros */
  n?: number
}
export interface ProfileData {
  iso3: string
  rc?: number
  pc?: number
  x: Record<string, ProfileYear>
  m: Record<string, ProfileYear>
}
export interface ProfileIndex {
  years: number[]
  partial: boolean
  names_dataset_id: string
  chapters: Record<string, Localized>
  labels: Record<string, string>
  ds: Record<Flow, Record<string, Record<string, string>>>
  datasets: Record<string, Dataset>
}

const cache = new Map<string, Promise<ProfileData | null>>()
let indexPromise: Promise<ProfileIndex | null> | null = null

export function useProfile() {
  const { baseURL } = useRuntimeConfig().app
  const pindex = useState<ProfileIndex | null>('profile-index', () => null)

  async function loadIndex() {
    // 404 = perfil ainda não publicado (capítulos incompletos): a seção simplesmente não aparece.
    // Confere o formato: um servidor com fallback de SPA devolve o HTML do app com status 200.
    indexPromise ??= $fetch<ProfileIndex>(`${baseURL}data/profile/index.json`)
      .then((d) => (d && typeof d === 'object' && Array.isArray(d.years) && d.years.length ? d : null))
      .catch(() => null)
    pindex.value = await indexPromise
    return pindex.value
  }

  function load(iso3: string) {
    if (!cache.has(iso3)) {
      cache.set(
        iso3,
        $fetch<ProfileData>(`${baseURL}data/profile/${iso3}.json`)
          .then((d) => (d && typeof d === 'object' && d.iso3 === iso3 ? d : null))
          .catch(() => null),
      )
    }
    return cache.get(iso3)!
  }

  return { pindex, loadIndex, load }
}
