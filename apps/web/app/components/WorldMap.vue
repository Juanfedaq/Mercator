<script setup lang="ts">
// Mapa-múndi persistente. Decisão: docs/decisions/0005-map-stack.md
// Projeção Equal Earth fixa num espaço de 1000 unidades; a "câmera" é o viewBox do SVG,
// animado entre enquadramentos (zoom no país, deslocamento quando o painel abre).
import { geoEqualEarth, geoGraticule10, geoPath } from 'd3-geo'
import { interpolateNumber } from 'd3-interpolate'
import { feature } from 'topojson-client'
import type { GeometryCollection, Topology } from 'topojson-specification'
import type { Feature, FeatureCollection, MultiPolygon } from 'geojson'

const props = defineProps<{
  selected?: string
  panelOpen?: boolean
  /** cartão de insight visível à esquerda (desktop) / no topo (mobile) */
  sideCard?: boolean
  /** cor de preenchimento por ISO3; país ausente = sem dado */
  fills?: Record<string, string>
  /** camada com dados no mapa: país sem valor fica claro (--land-empty), não escuro */
  choropleth?: boolean
  /** arcos de fluxo (comércio): origem → destino em ISO3; w = valor relativo ao maior (0–1) */
  arcs?: { from: string; to: string; w: number }[]
  /** mapa só de fundo (camada Preços, com o painel por cima): sem hover, clique nem tooltip */
  backdrop?: boolean
  /** ISO3 com valor ESTIMADO (dados espelho, ADR 0014): ganham hachura sobre a cor */
  hatched?: string[]
}>()
const emit = defineEmits<{ select: [iso3: string] }>()

type VB = [number, number, number, number]
type Bounds = [[number, number], [number, number]]
/** bounds: país inteiro; main: só o maior polígono (França sem a Guiana) — é o que a câmera enquadra */
interface Shape { key: string; iso3?: string; name: string; d: string; bounds: Bounds; main: Bounds; c: [number, number] }

const W = 1000
const projection = geoEqualEarth().fitWidth(W, { type: 'Sphere' })
// 1 casa decimal (0,1 de 1000 unidades): ~30% menos texto no SVG, invisível mesmo no zoom máximo (W/9)
const path = geoPath(projection).digits(1)
const H = Math.ceil(path.bounds({ type: 'Sphere' })[1][1])
const spherePath = path({ type: 'Sphere' }) ?? ''
const graticulePath = path(geoGraticule10()) ?? ''

const shapes = shallowRef<Shape[]>([])

/** Maior polígono do país: âncora dos arcos e enquadramento (França → França, não o meio do Atlântico). */
function mainPart(f: Feature): Feature {
  if (f.geometry?.type !== 'MultiPolygon') return f
  let best: Feature | undefined
  let area = -1
  for (const coords of (f.geometry as MultiPolygon).coordinates) {
    const g: Feature = { type: 'Feature', properties: {}, geometry: { type: 'Polygon', coordinates: coords } }
    const a = path.area(g)
    if (a > area) [area, best] = [a, g]
  }
  return best ?? f
}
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
    main: path.bounds(mainPart(f)) as Bounds,
    c: path.centroid(mainPart(f)) as [number, number],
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
    left: props.sideCard && !props.panelOpen ? (16 + 360 + 8) / size.w : 0, // largura de InsightCard/ProductionCard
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

// Enquadramento do mundo sem a Antártida (abaixo de 60°S nunca há dado): mapa maior, sobretudo no celular.
const SOUTH = projection([0, -60])![1]

function target(): VB {
  const world: Bounds = [[0, 0], [W, SOUTH]]
  const s = props.selected ? shapes.value.find((x) => x.iso3 === props.selected) : undefined
  if (!s) return frame(world, 1.04)
  // Países que cruzam o antimeridiano (ex.: Fiji) têm caixa gigante: limita ao mundo.
  const span = s.main[1][0] - s.main[0][0]
  if (span > W * 0.8) return frame(world, 1.04)
  // com arcos, enquadra o país e os parceiros (senão os arcos saem da tela)
  const ends = arcGeoms.value.flatMap((a) => [a.p0, a.p1])
  if (ends.length) {
    const xs = [s.main[0][0], s.main[1][0], ...ends.map((p) => p[0])]
    const ys = [s.main[0][1], s.main[1][1], ...ends.map((p) => p[1])]
    return frame([[Math.min(...xs), Math.min(...ys)], [Math.max(...xs), Math.max(...ys)]], 1.25, W / 9)
  }
  return frame(s.main, 2.4, W / 9)
}

let raf = 0
/** enquadramento de destino da última animação (a câmera pode estar no meio do caminho) */
let goal: VB = [0, 0, W, H]
function animateTo(to: VB, duration = 900) {
  cancelAnimationFrame(raf)
  goal = to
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
    if (!userMoved) animateTo(target(), 0)
  })
  if (container.value) ro.observe(container.value)
})
onBeforeUnmount(() => {
  ro?.disconnect()
  cancelAnimationFrame(raf)
})

// ---------- arcos de fluxo ----------
const byIso3 = computed(() => new Map(shapes.value.filter((s) => s.iso3).map((s) => [s.iso3!, s])))
const arcGeoms = computed(() =>
  (props.arcs ?? []).flatMap((a) => {
    const s0 = byIso3.value.get(a.from)
    const s1 = byIso3.value.get(a.to)
    if (!s0 || !s1 || s0 === s1) return []
    const [p0, p1] = [s0.c, s1.c]
    // curva quadrática: controle deslocado na perpendicular, 25% da distância (sempre "para cima" no mapa)
    const [dx, dy] = [p1[0] - p0[0], p1[1] - p0[1]]
    const len = Math.hypot(dx, dy) || 1
    let [nx, ny] = [-dy / len, dx / len]
    if (ny > 0) [nx, ny] = [-nx, -ny]
    const k = len * 0.25
    const q: [number, number] = [(p0[0] + p1[0]) / 2 + nx * k, (p0[1] + p1[1]) / 2 + ny * k]
    const d = `M${p0[0].toFixed(1)},${p0[1].toFixed(1)}Q${q[0].toFixed(1)},${q[1].toFixed(1)} ${p1[0].toFixed(1)},${p1[1].toFixed(1)}`
    return [{ key: `${a.from}>${a.to}`, d, p0, p1, width: 1.25 + 3.25 * Math.sqrt(Math.max(0, Math.min(1, a.w))) }]
  }),
)
const arcKey = computed(() => arcGeoms.value.map((a) => a.key).join('|'))
const partners = computed(() => new Set((props.arcs ?? []).flatMap((a) => [a.from, a.to])))
// Arcos NÃO usam vector-effect: com non-scaling-stroke o Chrome calcula o tracejado (animação de desenho)
// em px de tela e o arco sai picotado no zoom. A espessura em px vira unidades do mapa aqui.
const unit = computed(() => viewBox.value[2] / Math.max(1, size.w))

watch([() => props.selected, () => props.panelOpen, () => props.sideCard, shapes], () => {
  userMoved = false
  animateTo(target())
})
// Parceiros mudaram (outro ano, fluxo ou produto) com o mesmo país: só move a câmera se algum ponto sair da tela.
// Assim o ▶ não fica "pulando" de enquadramento a cada ano.
watch(arcKey, () => {
  const [x, y, w, h] = goal
  const { top, right, bottom, left } = insets()
  const box = [x + w * left, y + h * top, x + w * (1 - right), y + h * (1 - bottom)]
  const out = arcGeoms.value.some(({ p1, p0 }) =>
    [p0, p1].some(([px, py]) => px < box[0]! || px > box[2]! || py < box[1]! || py > box[3]!),
  )
  if (out) animateTo(target())
})

// ---------- hover / tooltip ----------
const hovered = ref<Shape>()
const pointer = reactive({ x: 0, y: 0 })
const hatchedShapes = computed(() => {
  const set = new Set(props.hatched ?? [])
  return set.size ? shapes.value.filter((sh) => sh.iso3 && set.has(sh.iso3)) : []
})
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
  if (dragged) return // fim de um arrasto não é clique
  const s = shapeFrom(e)
  if (s?.iso3) emit('select', s.iso3)
}

// ---------- câmera manual: roda/pinça = zoom, arrastar = mover ----------
// O usuário mexe direto no viewBox. Seleção, painel e arcos continuam enquadrando sozinhos (animateTo);
// depois de mexer à mão, redimensionar a janela não "rouba" a câmera (userMoved).
const MIN_W = W / 40 // zoom máximo: ~25 unidades na largura (Cingapura, Malta, Caribe)
const MAX_W = W * 1.4
let userMoved = false

/** unidades do mapa por px de tela (preserveAspectRatio "meet") */
function scaleNow() {
  const [, , w, h] = viewBox.value
  return Math.max(w / Math.max(1, size.w), h / Math.max(1, size.h))
}
/** ponto do mapa sob (cx, cy) em px do container */
function toMap(cx: number, cy: number): [number, number] {
  const [x, y, w, h] = viewBox.value
  const s = scaleNow()
  return [x + w / 2 + (cx - size.w / 2) * s, y + h / 2 + (cy - size.h / 2) * s]
}
function clampVB(vb: VB): VB {
  let [x, y, w, h] = vb
  const k = Math.min(Math.max(w, MIN_W), MAX_W) / w
  w *= k
  h *= k
  // o centro não sai do mundo
  const cx = Math.min(Math.max(x + w / 2, 0), W)
  const cy = Math.min(Math.max(y + h / 2, 0), H)
  return [cx - w / 2, cy - h / 2, w, h]
}
function setManual(vb: VB) {
  cancelAnimationFrame(raf)
  userMoved = true
  viewBox.value = clampVB(vb)
  goal = viewBox.value
}
/** zoom por fator k (>1 aproxima) mantendo fixo o ponto sob (cx, cy) */
function zoomAt(k: number, cx: number, cy: number) {
  const [x, y, w, h] = viewBox.value
  const nw = Math.min(Math.max(w / k, MIN_W), MAX_W)
  const kk = w / nw
  const [mx, my] = toMap(cx, cy)
  setManual([mx - (mx - x) / kk, my - (my - y) / kk, w / kk, h / kk])
}
function onWheel(e: WheelEvent) {
  if (props.backdrop) return
  e.preventDefault()
  const r = container.value!.getBoundingClientRect()
  // deltaMode 1 = linhas (Firefox); trackpad manda deltas pequenos e contínuos
  const d = e.deltaMode === 1 ? e.deltaY * 16 : e.deltaY
  zoomAt(Math.exp(-d * 0.0015), e.clientX - r.left, e.clientY - r.top)
}

const pts = new Map<number, { x: number; y: number }>()
let dragged = false
let downAt = { x: 0, y: 0 }
let pinchDist = 0
function onDown(e: PointerEvent) {
  if (props.backdrop) return
  pts.set(e.pointerId, { x: e.clientX, y: e.clientY })
  if (pts.size === 1) {
    dragged = false
    downAt = { x: e.clientX, y: e.clientY }
  }
  if (pts.size === 2) {
    const [a, b] = [...pts.values()]
    pinchDist = Math.hypot(a!.x - b!.x, a!.y - b!.y)
  }
}
function onPointerMove(e: PointerEvent) {
  const prev = pts.get(e.pointerId)
  if (!prev) return
  const cur = { x: e.clientX, y: e.clientY }
  if (pts.size === 1) {
    if (!dragged && Math.hypot(cur.x - downAt.x, cur.y - downAt.y) < 5) return // tolerância de clique
    if (!dragged) container.value?.setPointerCapture(e.pointerId)
    dragged = true
    hovered.value = undefined
    const s = scaleNow()
    const [x, y, w, h] = viewBox.value
    setManual([x - (cur.x - prev.x) * s, y - (cur.y - prev.y) * s, w, h])
  } else if (pts.size === 2) {
    dragged = true
    pts.set(e.pointerId, cur)
    const [a, b] = [...pts.values()]
    const dist = Math.hypot(a!.x - b!.x, a!.y - b!.y)
    const r = container.value!.getBoundingClientRect()
    if (pinchDist > 0) zoomAt(dist / pinchDist, (a!.x + b!.x) / 2 - r.left, (a!.y + b!.y) / 2 - r.top)
    pinchDist = dist
    return
  }
  pts.set(e.pointerId, cur)
}
function onUp(e: PointerEvent) {
  pts.delete(e.pointerId)
  pinchDist = 0
  // o clique dispara depois do pointerup: zera o "arrastou" só no próximo ciclo
  if (pts.size === 0 && dragged) setTimeout(() => (dragged = false), 0)
}

/** botões + / − / ⟲ (acessíveis por teclado) */
function zoomButton(k: number) {
  zoomAt(k, size.w / 2, size.h / 2)
}
function resetView() {
  userMoved = false
  animateTo(target())
}
defineExpose({ zoomButton, resetView })
</script>

<template>
  <div ref="container" class="map"
    :class="{ ready, focused: !!selected, choropleth, backdrop }"
    @pointerleave="hovered = undefined"
    @wheel="onWheel"
    @pointerdown="onDown"
    @pointermove="onPointerMove"
    @pointerup="onUp"
    @pointercancel="onUp"
  >
    <svg :viewBox="viewBox.join(' ')" preserveAspectRatio="xMidYMid meet" role="img" :aria-label="$t('app.tagline')">
      <defs>
        <radialGradient id="ocean" cx="50%" cy="42%" r="70%">
          <stop offset="0%" stop-color="#121826" />
          <stop offset="100%" stop-color="#0b0f17" />
        </radialGradient>
        <!-- hachura dos valores estimados: espessura e espaçamento em pixels de tela (acompanham o zoom) -->
        <!-- duas linhas (escura + clara): legível tanto sobre o tom mais claro quanto sobre o mais forte -->
        <pattern id="hatch" patternUnits="userSpaceOnUse" :width="6 * unit" :height="6 * unit" patternTransform="rotate(45)">
          <line class="hatch-dark" :x1="1 * unit" y1="0" :x2="1 * unit" :y2="6 * unit" :style="{ strokeWidth: 1.4 * unit }" />
          <line class="hatch-light" :x1="2.4 * unit" y1="0" :x2="2.4 * unit" :y2="6 * unit" :style="{ strokeWidth: 1.2 * unit }" />
        </pattern>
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
          :class="{ 'is-selected': s === selectedShape, 'no-data': !s.iso3, antarctica: s.iso3 === 'ATA', 'is-partner': !!s.iso3 && partners.has(s.iso3) }"
          :style="s.iso3 && fills?.[s.iso3] ? { fill: fills[s.iso3] } : undefined"
        />
      </g>
      <g v-if="hatchedShapes.length" class="hatches" aria-hidden="true">
        <path v-for="s in hatchedShapes" :key="s.key" :d="s.d" fill="url(#hatch)" />
      </g>
    </svg>

    <!-- Camada de cima, separada (própria camada de composição): hover, seleção e arcos mudam sem repintar os
         241 países. Mesmo viewBox, sem eventos de ponteiro. Ver docs/design.md, "Desempenho do mapa". -->
    <svg class="overlay" :viewBox="viewBox.join(' ')" preserveAspectRatio="xMidYMid meet" aria-hidden="true">
      <template v-if="hovered && hovered !== selectedShape">
        <path class="outline outline-hover-halo" :d="hovered.d" />
        <path class="outline outline-hover" :d="hovered.d" />
      </template>
      <template v-if="selectedShape">
        <path class="outline outline-selected-glow" :d="selectedShape.d" />
        <path class="outline outline-selected" :d="selectedShape.d" />
      </template>

      <!-- cada arco tem chave própria (origem>destino): ao trocar de ano (▶), o parceiro que continua só muda de
           espessura (transição); o que entra se desenha; o que sai some -->
      <g v-if="arcGeoms.length" class="arcs" aria-hidden="true">
        <path v-for="a in arcGeoms" :key="`h${a.key}`" class="arc-halo" :d="a.d" :style="{ strokeWidth: (a.width + 3) * unit }" pathLength="1" />
        <path v-for="a in arcGeoms" :key="a.key" class="arc" :d="a.d" :style="{ strokeWidth: a.width * unit }" pathLength="1" />
        <!-- ponto no destino: traço de comprimento zero com ponta redonda = círculo em px de tela, em qualquer zoom -->
        <path v-for="a in arcGeoms" :key="`eh${a.key}`" class="arc-end arc-end-halo" :d="`M${a.p1[0]},${a.p1[1]}l0,0`" />
        <path v-for="a in arcGeoms" :key="`e${a.key}`" class="arc-end" :d="`M${a.p1[0]},${a.p1[1]}l0,0`" />
      </g>
    </svg>

    <div v-if="!backdrop" class="zoom glass" role="group" :aria-label="$t('map.zoom')">
      <button type="button" :aria-label="$t('map.zoomIn')" :title="$t('map.zoomIn')" @click="zoomButton(1.6)">+</button>
      <button type="button" :aria-label="$t('map.zoomOut')" :title="$t('map.zoomOut')" @click="zoomButton(1 / 1.6)">−</button>
      <button type="button" :aria-label="$t('map.reset')" :title="$t('map.reset')" @click="resetView">⟲</button>
    </div>

    <MapTooltip v-if="!backdrop" :shape="hovered" :x="pointer.x" :y="pointer.y">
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
.map { touch-action: none; cursor: grab; }
.zoom {
  position: fixed;
  z-index: 9;
  right: 16px;
  bottom: 16px;
  display: flex;
  flex-direction: column;
  padding: 4px;
  gap: 2px;
  border-radius: var(--radius-m);
}
.zoom button {
  width: 34px;
  height: 34px;
  border: 0;
  border-radius: var(--radius-s);
  background: none;
  color: var(--text-secondary);
  font: inherit;
  font-size: 18px;
  line-height: 1;
  cursor: pointer;
}
.zoom button:hover { background: var(--surface-3); color: var(--text-primary); }
/* celular/tablet: pinça e arrasto; os botões disputariam espaço com o dock */
@media (max-width: 1099px) { .zoom { display: none; } }
.backdrop { touch-action: auto; cursor: default; }
.backdrop svg { pointer-events: none; }
.backdrop .countries { opacity: 0.55; }
.overlay {
  position: absolute;
  inset: 0;
  pointer-events: none;
  will-change: transform;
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
  transition: fill var(--dur-slow) var(--ease-out), fill-opacity var(--dur-slow) var(--ease-out),
    filter var(--dur-fast) var(--ease-out);
}
/* hover = contorno (abaixo), nunca filter: filtro em <path> grande (Rússia, Canadá) força repintura cara */
/* coroplético: sem dado/zero = quase branco; a cor cresce com o valor (pedido do usuário, docs/design.md) */
.choropleth .country { fill: var(--land-empty); }
.choropleth .country.antarctica { fill: var(--land); } /* nunca tem dado: branca, viraria uma faixa enorme */
.country.no-data { cursor: default; }
.focused .country:not(.is-selected):not(.is-partner) { fill-opacity: 0.45; }
.hatches { pointer-events: none; }
.hatch-dark { stroke: var(--hatch-dark); }
.hatch-light { stroke: var(--hatch-light); }
.focused .hatches { opacity: 0.6; }
/* fill-opacity, não opacity: opacity em 240 <path> cria uma camada de composição por país (hover travava) */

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
.arcs { pointer-events: none; }
.arc, .arc-halo {
  fill: none;
  stroke-linecap: round;
  /* desenha da origem ao destino: a direção do fluxo é o próprio traço */
  stroke-dasharray: 1;
  stroke-dashoffset: 1;
  animation: arc-draw 900ms var(--ease-out) forwards;
  transition: stroke-width var(--dur-slow) var(--ease-out);
}
.arc { stroke: var(--text-primary); }
.arc-halo { stroke: var(--bg); stroke-opacity: 0.7; }
.arc-end {
  fill: none;
  stroke: var(--text-primary);
  stroke-width: 8;
  stroke-linecap: round;
  vector-effect: non-scaling-stroke;
  opacity: 0;
  animation: arc-end 300ms var(--ease-out) 750ms forwards;
}
.arc-end-halo { stroke: var(--bg); stroke-width: 11; }
@keyframes arc-draw { to { stroke-dashoffset: 0; } }
@keyframes arc-end { to { opacity: 1; } }
@media (prefers-reduced-motion: reduce) {
  .arc, .arc-halo { animation: none; stroke-dashoffset: 0; }
  .arc-end { animation: none; opacity: 1; }
}
.outline-selected {
  stroke: var(--accent);
  stroke-width: 1.5;
}
/* brilho = traço largo translúcido, não filter: drop-shadow (repintava a cada movimento do mouse) */
.outline-selected-glow {
  stroke: var(--accent);
  stroke-width: 7;
  stroke-opacity: 0.22;
  stroke-linejoin: round;
}
</style>
