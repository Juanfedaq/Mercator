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
