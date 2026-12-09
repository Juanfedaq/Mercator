// Formatação de números sensível ao idioma. Sempre com tabular-nums no CSS (.num).

export function formatUSD(v: number, locale: string, compact = true): string {
  return new Intl.NumberFormat(locale, {
    style: 'currency',
    currency: 'USD',
    notation: compact ? 'compact' : 'standard',
    maximumFractionDigits: compact ? (v >= 1e9 ? 2 : 1) : 0,
  }).format(v)
}

export function formatTonnes(kg: number, locale: string): string {
  return `${new Intl.NumberFormat(locale, { notation: 'compact', maximumFractionDigits: 1 }).format(kg / 1000)} t`
}

export function formatShare(part: number, total: number, locale: string): string {
  return new Intl.NumberFormat(locale, { style: 'percent', maximumFractionDigits: 1 }).format(part / total)
}

export function formatDate(iso: string, locale: string): string {
  return new Intl.DateTimeFormat(locale, { dateStyle: 'medium' }).format(new Date(iso))
}

export function formatPrice(v: number, locale: string): string {
  return new Intl.NumberFormat(locale, {
    style: 'currency',
    currency: 'USD',
    maximumFractionDigits: v >= 1000 ? 0 : 2,
    minimumFractionDigits: v >= 1000 ? 0 : 2,
  }).format(v)
}

export function formatChange(r: number, locale: string): string {
  return new Intl.NumberFormat(locale, { style: 'percent', maximumFractionDigits: 1, signDisplay: 'exceptZero' }).format(r)
}

/** "2026-11" → "nov. de 2026" / "Nov 2026" */
export function formatMonth(ym: string, locale: string): string {
  const [y, m] = ym.split('-').map(Number)
  return new Intl.DateTimeFormat(locale, { month: 'short', year: 'numeric', timeZone: 'UTC' }).format(
    new Date(Date.UTC(y!, m! - 1, 1)),
  )
}

/** Quantidade já em toneladas (FAOSTAT): "3,4 mi t". */
export function formatT(t: number, locale: string): string {
  return `${new Intl.NumberFormat(locale, { notation: 'compact', maximumFractionDigits: 1 }).format(t)} t`
}

/** Número compacto com unidade livre ("1,9 mi ha", "1.743 kg/ha"). */
export function formatQty(v: number, unit: string, locale: string, compact = true): string {
  return `${new Intl.NumberFormat(locale, { notation: compact ? 'compact' : 'standard', maximumFractionDigits: 1 }).format(v)} ${unit}`
}
