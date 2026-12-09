// Rampas de DADOS (JS precisa dos valores para colorir o mapa). Validadas com a skill dataviz
// contra --surface-1 (#0f131b). Tokens de UI ficam em assets/css/tokens.css. Ver docs/design.md.

/** Sequencial azul, âncora invertida para o escuro: perto de zero = escuro, alto = claro. */
export const SEQ_TRADE = ['#0e3d7e', '#1757ac', '#2370cd', '#338ced', '#6aabf1', '#b6d5f8'] as const

/**
 * Sequencial laranja (produção, cor da série 2): mesmas luminosidades OKLCH da rampa azul, matiz girando
 * 38°→74° para o âmbar nos tons claros (evita o salmão). Validada como a azul: L monotônica, ΔL ≥ 0,06.
 */
export const SEQ_PROD = ['#7a0f00', '#9f2d00', '#bc4801', '#db6403', '#f88400', '#fec790'] as const

/** Arredonda para 2 algarismos significativos (limites de legenda legíveis). */
function nice(v: number): number {
  if (v <= 0) return 0
  const p = 10 ** (Math.floor(Math.log10(v)) - 1)
  return Math.round(v / p) * p
}

/** Limites de classe por quantis: cada cor cobre ~o mesmo número de países (dados muito assimétricos). */
export function quantileBreaks(values: number[], classes = SEQ_TRADE.length): number[] {
  const sorted = values.filter((v) => v > 0).sort((a, b) => a - b)
  if (sorted.length < classes) return [...new Set(sorted.slice(1).map(nice))]
  const breaks: number[] = []
  for (let i = 1; i < classes; i++) {
    const b = nice(sorted[Math.floor((i / classes) * sorted.length)]!)
    if (!breaks.includes(b)) breaks.push(b)
  }
  return breaks
}

export function classify(v: number, breaks: number[]): number {
  let i = 0
  while (i < breaks.length && v >= breaks[i]!) i++
  return i
}
