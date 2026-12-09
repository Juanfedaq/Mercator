import countries from 'i18n-iso-countries'
import pt from 'i18n-iso-countries/langs/pt.json'
import en from 'i18n-iso-countries/langs/en.json'

countries.registerLocale(pt)
countries.registerLocale(en)

/** world-atlas usa ISO 3166-1 numérico; o Mercator usa ISO3 internamente (CLAUDE.md). */
export function numericToIso3(id: string | number | undefined): string | undefined {
  if (id == null) return undefined
  return countries.numericToAlpha3(String(id).padStart(3, '0')) || undefined
}

export function isIso3(code: string): boolean {
  return countries.isValid(code)
}

const displayNames = new Map<string, Intl.DisplayNames>()
function regionNames(locale: string) {
  const tag = locale === 'en' ? 'en' : 'pt-BR'
  if (!displayNames.has(tag)) displayNames.set(tag, new Intl.DisplayNames([tag], { type: 'region' }))
  return displayNames.get(tag)!
}

/**
 * Nome do país no idioma atual. Ordem: exceção em `countryNames` (i18n) → nome curto do CLDR
 * (Intl.DisplayNames, pt-BR/en) → nome do i18n-iso-countries → fallback (Natural Earth).
 * O CLDR substitui os nomes do i18n-iso-countries, que em PT troca os dois Congos e usa grafia de Portugal.
 */
export function useCountryName() {
  const { locale, t, te } = useI18n()
  return (iso3: string | undefined, fallback = '') => {
    if (!iso3) return fallback
    const key = `countryNames.${iso3}`
    if (te(key)) return t(key)
    const a2 = countries.alpha3ToAlpha2(iso3)
    const cldr = a2 ? regionNames(locale.value).of(a2) : undefined
    return (cldr && cldr !== a2 ? cldr : countries.getName(iso3, locale.value)) || fallback
  }
}

/** Nome curto do CLDR num idioma específico (sem as exceções do i18n). Para busca. */
export function regionName(iso3: string, locale: string): string {
  const a2 = countries.alpha3ToAlpha2(iso3)
  return (a2 && regionNames(locale).of(a2)) || ''
}

/** Todos os ISO3 conhecidos (para a busca de países). */
export function allIso3(): string[] {
  return Object.keys(countries.getAlpha3Codes())
}

/** Texto comparável: minúsculas, sem acentos. */
export function fold(s: string): string {
  return s.normalize('NFD').replace(/\p{Diacritic}/gu, '').toLowerCase()
}
