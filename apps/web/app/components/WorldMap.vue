<script setup lang="ts">
// Mapa-múndi persistente. Decisão: docs/decisions/0005-map-stack.md
// Projeção Equal Earth fixa num espaço de 1000 unidades; a "câmera" é o viewBox do SVG,
// animado entre enquadramentos (zoom no país, deslocamento quando o painel abre).
import { geoEqualEarth, geoGraticule10, geoPath } from 'd3-geo'
import { interpolateNumber } from 'd3-interpolate'
import { feature } from 'topojson-client'
import type { GeometryCollection, Topology } from 'topojson-specification'
import type { FeatureCollection } from 'geojson'

const props = defineProps<{ selected?: string; panelOpen?: boolean }>()
const emit = defineEmits<{ select: [iso3: string] }>()

type VB = [number, number, number, number]
type Bounds = [[number, number], [number, number]]
interface Shape { key: string; iso3?: string; name: string; d: string; bounds: Bounds }

const W = 1000
const projection = geoEqualEarth().fitWidth(W, { type: 'Sphere' })
const path = geoPath(projection)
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
 * Frações da tela cobertas pela interface: barra no topo, painel à direita (desktop)
 * ou folha inferior (mobile). Os valores espelham AppPanel.vue / TopBar.vue.
 */
function insets() {
  const mobile = size.w < 720
  const top = (16 + 56 + 8) / size.h
  const right = props.panelOpen && !mobile ? (Math.min(440, size.w * 0.92) + 32) / size.w : 0
  const bottom = props.panelOpen && mobile ? 0.5 : 0
  return { top, right, bottom }
}

/** Enquadra a caixa [x0,y0,x1,y1] na área livre da tela (fora da barra e do painel). */
function frame(b: Bounds, pad: number, minSpan = 0): VB {
  const { top, right, bottom } = insets()
  const fw = 1 - right
  const fh = 1 - top - bottom
  const avail = (size.w * fw) / (size.h * fh)
  let w = Math.max((b[1][0] - b[0][0]) * pad, minSpan)
  let h = Math.max((b[1][1] - b[0][1]) * pad, minSpan / avail)
  if (w / h > avail) h = w / avail
  else w = h * avail
  const cx = (b[0][0] + b[1][0]) / 2
  const cy = (b[0][1] + b[1][1]) / 2
  const totalH = h / fh
  return [cx - w / 2, cy - h / 2 - top * totalH, w / fw, totalH]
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

watch([() => props.selected, () => props.panelOpen, shapes], () => animateTo(target()))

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
  <div ref="container" class="map" :class="{ ready, focused: !!selected }" @pointerleave="hovered = undefined">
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
          :class="{ 'is-selected': s === selectedShape, 'no-data': !s.iso3 }"
        />
      </g>

      <path v-if="hovered && hovered !== selectedShape" class="outline outline-hover" :d="hovered.d" />
      <path v-if="selectedShape" class="outline outline-selected" :d="selectedShape.d" />
    </svg>

    <MapTooltip :shape="hovered" :x="pointer.x" :y="pointer.y" />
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
  transition: fill var(--dur-fast) var(--ease-out), opacity var(--dur-slow) var(--ease-out);
}
.country:hover { fill: var(--land-hover); }
.country.no-data { cursor: default; }
.focused .country:not(.is-selected) { opacity: 0.55; }
.country.is-selected { fill: var(--land-selected); }

.outline {
  fill: none;
  pointer-events: none;
  vector-effect: non-scaling-stroke;
}
.outline-hover {
  stroke: var(--text-secondary);
  stroke-width: 1;
}
.outline-selected {
  stroke: var(--accent);
  stroke-width: 1.5;
  filter: drop-shadow(0 0 6px rgb(240 198 116 / 0.55));
}
</style>
