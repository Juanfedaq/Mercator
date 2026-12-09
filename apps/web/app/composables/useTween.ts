/** Valor numérico que "conta" até o alvo (números animados). Respeita prefers-reduced-motion. */
export function useTween(source: () => number, duration = 600) {
  const value = ref(source())
  let raf = 0
  watch(source, (to) => {
    cancelAnimationFrame(raf)
    if (!import.meta.client || matchMedia('(prefers-reduced-motion: reduce)').matches) {
      value.value = to
      return
    }
    const from = value.value
    const t0 = performance.now()
    const step = (now: number) => {
      const t = Math.min(1, (now - t0) / duration)
      const e = 1 - (1 - t) ** 3
      value.value = from + (to - from) * e
      if (t < 1) raf = requestAnimationFrame(step)
    }
    raf = requestAnimationFrame(step)
  })
  onBeforeUnmount(() => cancelAnimationFrame(raf))
  return value
}
