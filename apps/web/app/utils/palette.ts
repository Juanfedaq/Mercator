// Rampas de DADOS (JS precisa dos valores para colorir o mapa). Validadas com a skill dataviz
// contra --surface-1 (#0f131b). Tokens de UI ficam em assets/css/tokens.css. Ver docs/design.md.

/**
 * Rampas de INTENSIDADE (docs/design.md): perto de zero = escuro e apagado (some no fundo), alto = claro E mais
 * saturado. O topo nunca é pastel: tons claros e lavados liam como "menos" (feedback de uso). OKLCH com
 * L 0,39→0,80 e croma subindo; o matiz gira no topo (azul→ciano; laranja→claro, sem chegar ao dourado do acento) para o último passo se destacar. ΔE OKLab ≈ 8,5 entre passos vizinhos.
 */
export const SEQ_TRADE = ['#334272', '#37599b', '#3371c4', '#2b8ee2', '#11aef7', '#32d2fe'] as const

/** Sequencial laranja (produção, cor da série 2): matiz 32°→60°, do terracota apagado ao laranja vivo. O topo para antes do dourado: ΔE 10,6 do acento de UI #f0c674. */
export const SEQ_PROD = ['#632e2a', '#873b2f', '#ab4b2e', '#cf5d2f', '#f07231', '#fe9854'] as const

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
