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

/** Nome do país no idioma atual, com fallback para o nome do Natural Earth. */
export function useCountryName() {
  const { locale } = useI18n()
  return (iso3: string | undefined, fallback = '') =>
    (iso3 && countries.getName(iso3, locale.value)) || fallback
}
