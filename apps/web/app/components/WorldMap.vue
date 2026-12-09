<script setup lang="ts">
// Mapa-múndi persistente. Decisão: docs/decisions/0005-map-stack.md
// Projeção Equal Earth fixa num espaço de 1000 unidades; a "câmera" é o viewBox do SVG,
// animado entre enquadramentos (zoom no país, deslocamento quando o painel abre).
import { geoEqualEarth, geoGraticule10, geoPath } from 'd3-geo'
import { interpolateNumber } from 'd3-interpolate'
import { feature } from 'topojson-client'
import type { GeometryCollection, Topology } from 'topojson-specification'
import type { FeatureCollection } from 'geojson'

const props = defineProps<{
  selected?: string
  panelOpen?: boolean
  /** cartão de insight visível à esquerda (desktop) / no topo (mobile) */
  sideCard?: boolean
  /** cor de preenchimento por ISO3; país ausente = sem dado */
  fills?: Record<string, string>
  /** camada com dados no mapa: país sem valor fica claro (--land-empty), não escuro */
  choropleth?: boolean
}>()
const emit = defineEmits<{ select: [iso3: string] }>()

type VB = [number, number, number, number]
type Bounds = [[number, number], [number, number]]
interface Shape { key: string; iso3?: string; name: string; d: string; bounds: Bounds }

const W = 1000
const projection = geoEqualEarth().fitWidth(W, { type: 'Sphere' })
// 1 casa decimal (0,1 de 1000 unidades): ~30% menos texto no SVG, invisível mesmo no zoom máximo (W/9)
const path = geoPath(projection).digits(1)
const H = Math.ceil(path.bounds({ type: 'Sphere' })[1][1])
const spherePath = path({ type: 'Sphere' }) ?? ''
const graticulePath = path(geoGraticule10()) ?? ''

const shapes = shallowRef<Shape[]>([])
const byKey = computed(() => new Map(shapes.value.map((s) => [s.key, s])))
const ready = ref(false)
const { baseURL } = useRuntimeConfig().app

onMounted(async () => {
  const topo = (await (await fetch(`${baseURL}geo/countries-50m.json`)).json()) as Topology
  const fc = feature(topo, topo.objects.countries as GeometryCollection) as FeatureCollection
  shapes.value = fc.features.map((f, i) => ({
    key: String(f.id ?? `x${i}`),
    iso3: numericToIso3(f.id),
    name: (f.properties?.name as string) ?? '',
    d: path(f) ?? '',
    bounds: path.bounds(f) as Bounds,
  }))
  requestAnimationFrame(() => (ready.value = true))
})

// ---------- câmera ----------
const container = ref<HTMLElement>()
const size = reactive({ w: 1, h: 1 })
const viewBox = ref<VB>([0, 0, W, H])

/**
 * Frações da tela cobertas pela interface. Os valores em px espelham TopBar.vue, AppPanel.vue,
 * InsightCard.vue e DataDock.vue — se mudar o tamanho de algum deles, atualize aqui.
 */
function insets() {
  const mobile = size.w < 720
  const bar = 16 + 56 + 8
  if (mobile) {
    const card = props.sideCard && !props.panelOpen ? 150 : 0
    return {
      top: (bar + card) / size.h,
      bottom: props.panelOpen ? 0.5 : 160 / size.h,
      left: 0,
      right: 0,
    }
  }
  return {
    top: bar / size.h,
    bottom: 84 / size.h,
    left: props.sideCard && !props.panelOpen ? (16 + 360 + 8) / size.w : 0, // largura de InsightCard/PriceCard
    right: props.panelOpen ? (Math.min(440, size.w * 0.92) + 32) / size.w : 0,
  }
}

/** Enquadra a caixa [x0,y0,x1,y1] na área livre da tela (fora da barra, cartão, painel e dock). */
function frame(b: Bounds, pad: number, minSpan = 0): VB {
  const { top, right, bottom, left } = insets()
  const fw = 1 - left - right
  const fh = 1 - top - bottom
  const avail = (size.w * fw) / (size.h * fh)
  let w = Math.max((b[1][0] - b[0][0]) * pad, minSpan)
  let h = Math.max((b[1][1] - b[0][1]) * pad, minSpan / avail)
  if (w / h > avail) h = w / avail
  else w = h * avail
  const cx = (b[0][0] + b[1][0]) / 2
  const cy = (b[0][1] + b[1][1]) / 2
  const totalW = w / fw
  const totalH = h / fh
  return [cx - w / 2 - left * totalW, cy - h / 2 - top * totalH, totalW, totalH]
}

function target(): VB {
  const world: Bounds = [[0, 0], [W, H]]
  const s = props.selected ? shapes.value.find((x) => x.iso3 === props.selected) : undefined
  if (!s) return frame(world, 1.04)
  // Países que cruzam o antimeridiano (ex.: Fiji) têm caixa gigante: limita ao mundo.
  const span = s.bounds[1][0] - s.bounds[0][0]
  return span > W * 0.8 ? frame(world, 1.04) : frame(s.bounds, 2.4, W / 9)
}

let raf = 0
function animateTo(to: VB, duration = 900) {
  cancelAnimationFrame(raf)
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches
  if (reduce || duration === 0) {
    viewBox.value = to
    return
  }
  const from = [...viewBox.value]
  const lerp = from.map((v, i) => interpolateNumber(v, to[i]!))
  const t0 = performance.now()
  const ease = (t: number) => (t < 0.5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2)
  const step = (now: number) => {
    const t = Math.min(1, (now - t0) / duration)
    const e = ease(t)
    viewBox.value = lerp.map((f) => f(e)) as VB
    if (t < 1) raf = requestAnimationFrame(step)
  }
  raf = requestAnimationFrame(step)
}

let ro: ResizeObserver | undefined
onMounted(() => {
  ro = new ResizeObserver(([entry]) => {
    if (!entry) return
    size.w = entry.contentRect.width
    size.h = entry.contentRect.height
    animateTo(target(), 0)
  })
  if (container.value) ro.observe(container.value)
})
onBeforeUnmount(() => {
  ro?.disconnect()
  cancelAnimationFrame(raf)
})

watch([() => props.selected, () => props.panelOpen, () => props.sideCard, shapes], () => animateTo(target()))

// ---------- hover / tooltip ----------
const hovered = ref<Shape>()
const pointer = reactive({ x: 0, y: 0 })
const selectedShape = computed(() => shapes.value.find((s) => s.iso3 && s.iso3 === props.selected))

function shapeFrom(e: Event) {
  const key = (e.target as SVGElement | null)?.dataset?.key
  return key ? byKey.value.get(key) : undefined
}
function onMove(e: PointerEvent) {
  pointer.x = e.clientX
  pointer.y = e.clientY
  const s = shapeFrom(e)
  if (s !== hovered.value) hovered.value = s
}
function onClick(e: MouseEvent) {
  const s = shapeFrom(e)
  if (s?.iso3) emit('select', s.iso3)
}
</script>

<template>
  <div ref="container" class="map" :class="{ ready, focused: !!selected, choropleth }" @pointerleave="hovered = undefined">
    <svg :viewBox="viewBox.join(' ')" preserveAspectRatio="xMidYMid meet" role="img" :aria-label="$t('app.tagline')">
      <defs>
        <radialGradient id="ocean" cx="50%" cy="42%" r="70%">
          <stop offset="0%" stop-color="#121826" />
          <stop offset="100%" stop-color="#0b0f17" />
        </radialGradient>
      </defs>

      <path class="sphere" :d="spherePath" fill="url(#ocean)" />
      <path class="graticule" :d="graticulePath" />

      <g class="countries" @pointermove="onMove" @click="onClick">
        <path
          v-for="s in shapes"
          :key="s.key"
          :data-key="s.key"
          :d="s.d"
          class="country"
          :class="{ 'is-selected': s === selectedShape, 'no-data': !s.iso3, antarctica: s.iso3 === 'ATA' }"
          :style="s.iso3 && fills?.[s.iso3] ? { fill: fills[s.iso3] } : undefined"
        />
      </g>

      <template v-if="hovered && hovered !== selectedShape">
        <path class="outline outline-hover-halo" :d="hovered.d" />
        <path class="outline outline-hover" :d="hovered.d" />
      </template>
      <path v-if="selectedShape" class="outline outline-selected" :d="selectedShape.d" />
    </svg>

    <MapTooltip :shape="hovered" :x="pointer.x" :y="pointer.y">
      <template #default="{ iso3 }">
        <slot name="tooltip" :iso3="iso3" />
      </template>
    </MapTooltip>
  </div>
</template>

<style scoped>
.map {
  position: absolute;
  inset: 0;
  background: var(--bg);
}
svg {
  width: 100%;
  height: 100%;
  display: block;
}
.sphere {
  stroke: rgb(255 255 255 / 0.06);
  stroke-width: 1;
  vector-effect: non-scaling-stroke;
}
.graticule {
  fill: none;
  stroke: rgb(255 255 255 / 0.035);
  stroke-width: 0.5;
  vector-effect: non-scaling-stroke;
}

.countries {
  opacity: 0;
  transform: scale(0.985);
  transform-origin: center;
  transform-box: fill-box;
  transition: opacity 900ms var(--ease-out), transform 1400ms var(--ease-out);
}
.ready .countries {
  opacity: 1;
  transform: none;
}

.country {
  fill: var(--land);
  stroke: var(--bg);
  stroke-width: 0.6;
  vector-effect: non-scaling-stroke;
  cursor: pointer;
  /* recolorir ao trocar produto/ano/fluxo: transição lenta = o olho acompanha a mudança */
  transition: fill var(--dur-slow) var(--ease-out), opacity var(--dur-slow) var(--ease-out),
    filter var(--dur-fast) var(--ease-out);
}
/* hover = contorno (abaixo), nunca filter: filtro em <path> grande (Rússia, Canadá) força repintura cara */
/* coroplético: sem dado/zero = quase branco; a cor cresce com o valor (pedido do usuário, docs/design.md) */
.choropleth .country { fill: var(--land-empty); }
.choropleth .country.antarctica { fill: var(--land); } /* nunca tem dado: branca, viraria uma faixa enorme */
.country.no-data { cursor: default; }
.focused .country:not(.is-selected) { opacity: 0.45; }

.outline {
  fill: none;
  pointer-events: none;
  vector-effect: non-scaling-stroke;
}
.outline-hover-halo {
  stroke: var(--bg);
  stroke-width: 3.5;
  stroke-opacity: 0.85;
}
.outline-hover {
  stroke: var(--text-primary);
  stroke-width: 1.5;
}
.outline-selected {
  stroke: var(--accent);
  stroke-width: 1.5;
  filter: drop-shadow(0 0 6px rgb(240 198 116 / 0.55));
}
</style>
