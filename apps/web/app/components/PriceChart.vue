<script setup lang="ts">
// Gráfico de linha de preços (skill dataviz): linhas de 2px, grade recessiva, um único eixo,
// legenda direta na ponta de cada linha (≤ 2 séries), mira + tooltip no hover, faixa do ano selecionado.
import { scaleLinear } from 'd3-scale'
import { line } from 'd3-shape'
import type { PriceSeries } from '~/composables/usePrices'

const props = withDefaults(
  defineProps<{ series: PriceSeries[]; highlightYear?: number; height?: number; unitLabel: string }>(),
  { height: 180, highlightYear: undefined },
)
const { locale } = useI18n()
const COLORS = ['var(--series-1)', 'var(--series-2)', 'var(--series-3)'] // ordem fixa da paleta validada (máx. 3)

const el = ref<HTMLElement>()
const width = ref(300)
let ro: ResizeObserver | undefined
onMounted(() => {
  ro = new ResizeObserver(([e]) => e && (width.value = e.contentRect.width))
  if (el.value) ro.observe(el.value)
})
onBeforeUnmount(() => ro?.disconnect())

const pad = computed(() => ({ l: 48, r: props.series.length > 1 ? 58 : 12, t: 14, b: 22 }))
const toT = (ym: string) => {
  const [y, m] = ym.split('-').map(Number)
  return y! + (m! - 1) / 12
}
const domainT = computed<[number, number]>(() => {
  const pts = props.series.flatMap((s) => s.points)
  if (!pts.length) return [2010, 2027]
  return [toT(pts[0]![0]), toT(pts.at(-1)![0]) + 1 / 12]
})
const x = computed(() => scaleLinear().domain(domainT.value).range([pad.value.l, width.value - pad.value.r]))
const y = computed(() => {
  const max = Math.max(...props.series.flatMap((s) => s.points.map((p) => p[1])), 1)
  return scaleLinear().domain([0, max * 1.08]).nice(4).range([props.height - pad.value.b, pad.value.t])
})
const yTicks = computed(() => y.value.ticks(4))
const xTicks = computed(() => {
  const [a, b] = domainT.value
  const step = width.value < 360 ? 4 : 2
  const out = []
  for (let yr = Math.ceil(a); yr < b; yr += step) out.push(yr)
  return out
})

const paths = computed(() =>
  props.series.map((s, i) => {
    const gen = line<[string, number]>()
      .x((p) => x.value(toT(p[0])))
      .y((p) => y.value(p[1]))
    const last = s.points.at(-1)
    return {
      id: s.id,
      d: gen(s.points) ?? '',
      color: COLORS[i] ?? COLORS[0],
      label: shortName(s.name),
      end: last ? { x: x.value(toT(last[0])), y: y.value(last[1]) } : undefined,
    }
  }),
)
// rótulos diretos não podem se sobrepor: ordena por altura e empurra para baixo (mín. 14px entre eles)
const labels = computed(() => {
  const ls = paths.value.filter((p) => p.end).map((p) => ({ ...p, ly: p.end!.y }))
  const sorted = [...ls].sort((a, b) => a.ly - b.ly)
  for (let i = 1; i < sorted.length; i++) sorted[i]!.ly = Math.max(sorted[i]!.ly, sorted[i - 1]!.ly + 14)
  // se o último passou do fundo, sobe o grupo
  const over = (sorted.at(-1)?.ly ?? 0) - (props.height - pad.value.b)
  if (over > 0) for (const l of sorted) l.ly -= over
  return ls
})

const band = computed(() => {
  const yr = props.highlightYear
  if (!yr) return undefined
  const x0 = Math.max(x.value(yr), pad.value.l)
  const x1 = Math.min(x.value(yr + 1), width.value - pad.value.r)
  return x1 > x0 ? { x: x0, w: x1 - x0 } : undefined
})

// ---- hover ----
const hoverIndex = ref<number>()
const months = computed(() => props.series[0]?.points.map((p) => p[0]) ?? [])
function onMove(e: PointerEvent) {
  const rect = (e.currentTarget as SVGElement).getBoundingClientRect()
  const t = x.value.invert(e.clientX - rect.left)
  const ms = months.value
  if (!ms.length) return
  let best = 0
  for (let i = 1; i < ms.length; i++) if (Math.abs(toT(ms[i]!) - t) < Math.abs(toT(ms[best]!) - t)) best = i
  hoverIndex.value = best
}
const hover = computed(() => {
  const i = hoverIndex.value
  if (i === undefined) return undefined
  const ym = months.value[i]!
  const hx = x.value(toT(ym))
  return {
    x: hx,
    ym,
    flip: hx > width.value * 0.6,
    rows: props.series.map((s, k) => {
      const p = s.points.find((q) => q[0] === ym)
      return { label: shortName(s.name), color: COLORS[k], value: p?.[1], y: p ? y.value(p[1]) : undefined }
    }),
  }
})
const drawKey = computed(() => props.series.map((s) => s.id).join('|'))
</script>

<template>
  <div ref="el" class="chart" :style="{ height: `${height}px` }">
    <svg
      :width="width"
      :height="height"
      role="img"
      :aria-label="series.map((s) => s.name).join(', ')"
      @pointermove="onMove"
      @pointerleave="hoverIndex = undefined"
    >
      <g v-if="band">
        <rect class="band" :x="band.x" :y="pad.t" :width="band.w" :height="height - pad.t - pad.b" rx="3" />
        <line class="band-edge" :x1="band.x" :x2="band.x + band.w" :y1="pad.t" :y2="pad.t" />
      </g>

      <g class="grid">
        <g v-for="tk in yTicks" :key="tk">
          <line :x1="pad.l" :x2="width - pad.r" :y1="y(tk)" :y2="y(tk)" />
          <text :x="pad.l - 8" :y="y(tk)" dy="0.32em" text-anchor="end" class="num">
            {{ formatPrice(tk, locale).replace(/[,.]00$/, '') }}
          </text>
        </g>
        <text v-for="yr in xTicks" :key="yr" :x="x(yr)" :y="height - 6" text-anchor="middle" class="num">{{ yr }}</text>
      </g>

      <g :key="drawKey">
        <path v-for="p in paths" :key="p.id" :d="p.d" class="line" :style="{ stroke: p.color }" pathLength="1" />
      </g>

      <g v-if="series.length > 1" class="direct">
        <text v-for="l in labels" :key="l.id" :x="l.end!.x + 6" :y="l.ly" dy="0.32em">{{ l.label }}</text>
      </g>

      <g v-if="hover" class="hover">
        <line :x1="hover.x" :x2="hover.x" :y1="pad.t" :y2="height - pad.b" />
        <template v-for="r in hover.rows" :key="r.label">
          <circle v-if="r.y !== undefined" :cx="hover.x" :cy="r.y" r="4" :style="{ fill: r.color }" />
        </template>
      </g>
    </svg>

    <div v-if="hover" class="tip glass" :class="{ flip: hover.flip }" :style="{ left: `${hover.x}px` }">
      <p class="when">{{ formatMonth(hover.ym, locale) }}</p>
      <p v-for="r in hover.rows" :key="r.label" class="row num">
        <span class="sw" :style="{ background: r.color }" />
        <span v-if="series.length > 1" class="lbl">{{ r.label }}</span>
        <strong>{{ r.value !== undefined ? formatPrice(r.value, locale) : '—' }}</strong>
        <small>{{ unitLabel }}</small>
      </p>
    </div>
  </div>
</template>

<style scoped>
.chart { position: relative; width: 100%; }
svg { display: block; overflow: visible; touch-action: pan-y; }
.band { fill: rgb(255 255 255 / 0.06); transition: x var(--dur-base) var(--ease-out), width var(--dur-base) var(--ease-out); }
.band-edge { stroke: var(--accent); stroke-width: 2; stroke-linecap: round; transition: x1 var(--dur-base), x2 var(--dur-base); }
.grid line { stroke: var(--border); stroke-width: 1; }
.grid text { fill: var(--text-muted); font-size: 10px; }
.line {
  fill: none;
  stroke-width: 2;
  stroke-linejoin: round;
  stroke-linecap: round;
  stroke-dasharray: 1;
  stroke-dashoffset: 1;
  animation: draw 1100ms var(--ease-out) forwards;
}
@keyframes draw { to { stroke-dashoffset: 0; } }
@media (prefers-reduced-motion: reduce) { .line { animation: none; stroke-dashoffset: 0; } }
.direct text { fill: var(--text-secondary); font-size: 11px; font-weight: 500; }
.hover line { stroke: var(--text-muted); stroke-width: 1; stroke-dasharray: 2 3; }
.hover circle { stroke: var(--surface-2); stroke-width: 2; }

.tip {
  position: absolute;
  top: 18px;
  transform: translateX(12px);
  z-index: 2;
  pointer-events: none;
  padding: 6px 10px;
  border-radius: var(--radius-s);
  white-space: nowrap;
}
.tip.flip { transform: translateX(calc(-100% - 12px)); }
.when { margin: 0 0 2px; font-size: 11px; color: var(--text-muted); }
.row { display: flex; align-items: baseline; gap: 6px; margin: 0; font-size: 12px; }
.sw { width: 8px; height: 8px; border-radius: 2px; align-self: center; }
.lbl { color: var(--text-secondary); }
.row small { color: var(--text-muted); font-size: 10px; }
</style>
