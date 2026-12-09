// Rampas de DADOS (JS precisa dos valores para colorir o mapa). Validadas com a skill dataviz
// contra --surface-1 (#0f131b). Tokens de UI ficam em assets/css/tokens.css. Ver docs/design.md.

/**
 * Rampas de INTENSIDADE (docs/design.md): país sem dado/zero = quase branco (--land-empty #eef1f5);
 * pouco = tom leve; muito = cor mais forte e escura. OKLCH: L ≈ 0,89→0,40, croma alto no meio,
 * ΔE OKLab ≈ 9–11 entre passos vizinhos e ≈ 9 entre o 1º passo e o branco do "sem dado".
 */
export const SEQ_TRADE = ['#c2dafe', '#90bffa', '#5f9eef', '#3a7bdd', '#295abc', '#1f3c88'] as const

/** Sequencial laranja (produção, cor da série 2): do pêssego claro ao ferrugem escuro (matiz 75°→36°). */
export const SEQ_PROD = ['#f6d5b8', '#f1b285', '#ed8c55', '#db6436', '#b74528', '#882d22'] as const

/**
 * Cores para n classes (n = limites + 1). Com menos classes que a rampa (poucos países), espalha pela rampa
 * inteira: a classe mais alta sempre recebe a cor mais forte e a mais baixa o tom mais leve.
 */
export function rampFor(ramp: readonly string[], classes: number): string[] {
  if (classes >= ramp.length) return [...ramp]
  if (classes <= 1) return [ramp[ramp.length - 1]!]
  return Array.from({ length: classes }, (_, i) => ramp[Math.round((i * (ramp.length - 1)) / (classes - 1))]!)
}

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
