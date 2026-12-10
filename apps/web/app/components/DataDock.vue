<script setup lang="ts">
// Controles da visão (produto, fluxo, ano). Tudo vive na URL via useTrade().set().
const { t, locale } = useI18n()
const layer = useLayer()
const trade = useTrade()
const { index, product, flow, set } = trade
const prod = useProduction()
const lang = computed(() => (locale.value === 'en' ? 'en' : 'pt'))
const { show: showPalette } = usePalette()

// a linha do tempo segue a camada: comércio (poucos anos) ou produção (2000–hoje)
const isProd = computed(() => layer.value === 'production')
const years = computed(() => (isProd.value ? prod.years.value : (product.value?.years ?? [])))
const year = computed(() => (isProd.value ? prod.year.value : trade.year.value))
const yearIndex = computed(() => Math.max(0, years.value.indexOf(year.value ?? 0)))
const isPartial = (y: number) => !isProd.value && trade.isPartial(y)
/** Muitos anos não cabem como botões: vira um scrubber. */
const long = computed(() => years.value.length > 8)
const noProduction = computed(() => isProd.value && index.value && !prod.entry.value)
function onScrub(e: Event) {
  stop()
  const y = years.value[Number((e.target as HTMLInputElement).value)]
  if (y) set({ year: y })
}

// ▶ anima a linha do tempo, um ano por vez
const playing = ref(false)
let timer: ReturnType<typeof setInterval> | undefined
function stop() {
  playing.value = false
  clearInterval(timer)
}
function play() {
  if (playing.value) return stop()
  const ys = years.value
  if (ys.length < 2) return
  if (yearIndex.value === ys.length - 1) set({ year: ys[0] })
  playing.value = true
  timer = setInterval(() => {
    const i = yearIndex.value
    if (i >= ys.length - 1) return stop()
    set({ year: ys[i + 1] })
  }, long.value ? 650 : 1600)
}
watch([() => product.value?.hs, layer], stop)
onBeforeUnmount(stop)
</script>

<template>
  <div class="dock glass" role="group" :aria-label="t('dock.label')">
    <template v-if="index">
      <button class="picker" type="button" aria-haspopup="dialog" :title="t('dock.choose')" @click="showPalette">
        <span class="picker-text">
          <small>{{ t(`groups.${product?.group ?? 'other'}`) }}</small>
          <strong>{{ product?.name[lang] }}</strong>
        </span>
        <svg viewBox="0 0 16 16" width="12" height="12" aria-hidden="true"><path d="m4 6 4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" /></svg>
      </button>

      <div v-if="layer === 'trade'" class="divider" />

      <div v-if="layer === 'trade'" class="flows seg" role="radiogroup" :aria-label="t('dock.flow')">
        <span class="seg-indicator" :style="{ transform: `translateX(${flow === 'x' ? 0 : 100}%)` }" />
        <button role="radio" :aria-checked="flow === 'x'" :class="{ active: flow === 'x' }" @click="set({ flow: 'x' })">
          {{ t('flow.x') }}
        </button>
        <button role="radio" :aria-checked="flow === 'm'" :class="{ active: flow === 'm' }" @click="set({ flow: 'm' })">
          {{ t('flow.m') }}
        </button>
      </div>

      <div class="divider" />

      <p v-if="noProduction" class="soon">{{ t('dock.soon') }}</p>
      <div v-else class="timeline">
        <button class="play" :aria-label="playing ? t('dock.pause') : t('dock.play')" @click="play">
          <svg v-if="!playing" viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><path d="M4 2.5v11l9-5.5z" fill="currentColor" /></svg>
          <svg v-else viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><path d="M4 3h3v10H4zM9 3h3v10H9z" fill="currentColor" /></svg>
        </button>
        <div v-if="long" class="scrub">
          <span class="scrub-year num" aria-hidden="true">{{ year }}</span>
          <div class="scrub-track" :style="{ '--p': yearIndex / Math.max(1, years.length - 1) }">
            <input
              type="range"
              min="0"
              :max="years.length - 1"
              step="1"
              :value="yearIndex"
              :aria-label="t('dock.year')"
              :aria-valuetext="String(year)"
              @input="onScrub"
            >
            <div class="scrub-ticks num" aria-hidden="true">
              <span v-for="y in years.filter((y) => y % 5 === 0)" :key="y" :style="{ '--x': years.indexOf(y) / (years.length - 1) }">{{ y }}</span>
            </div>
          </div>
        </div>
        <div v-else class="years seg" role="radiogroup" :aria-label="t('dock.year')" :style="{ '--n': years.length }">
          <span class="seg-indicator" :style="{ transform: `translateX(${yearIndex * 100}%)` }" />
          <button
            v-for="y in years"
            :key="y"
            role="radio"
            class="num"
            :aria-checked="y === year"
            :class="{ active: y === year, partial: isPartial(y) }"
            :title="isPartial(y) ? t('dock.partial') : undefined"
            @click="stop(); set({ year: y })"
          >
            {{ y }}<sup v-if="isPartial(y)" aria-hidden="true">*</sup>
          </button>
        </div>
      </div>
    </template>

    <div v-else class="skeleton" />
  </div>
</template>

<style scoped>
.dock {
  position: fixed;
  z-index: 15;
  left: 16px;
  right: 16px;
  bottom: 16px;
  margin: 0 auto;
  width: fit-content;
  max-width: calc(100vw - 32px);
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px;
  border-radius: var(--radius-l);
  animation: rise-in var(--dur-slow) var(--ease-out) both;
  animation-delay: 150ms;
}
@keyframes rise-in { from { opacity: 0; transform: translateY(12px); } }

.divider { width: 1px; align-self: stretch; background: var(--border); }

.picker {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 150px;
  padding: 5px 10px 5px 12px;
  border: 0;
  border-radius: var(--radius-m);
  background: var(--accent-soft);
  color: var(--accent);
  cursor: pointer;
  transition: background var(--dur-fast), transform var(--dur-fast) var(--ease-out);
}
.picker:hover { background: rgb(240 198 116 / 0.22); }
.picker:active { transform: scale(0.97); }
.picker-text { display: flex; flex-direction: column; align-items: flex-start; flex: 1; line-height: 1.15; }
.picker small { font-size: 10px; letter-spacing: 0.08em; text-transform: uppercase; color: var(--text-muted); }
.picker strong { font-size: 13px; font-weight: 600; white-space: nowrap; }

/* controle segmentado genérico com indicador deslizante */
.seg {
  position: relative;
  display: grid;
  grid-auto-flow: column;
  grid-auto-columns: 1fr;
  padding: 3px;
  border-radius: var(--radius-m);
  background: var(--surface-1);
  box-shadow: inset 0 0 0 1px var(--border);
}
.seg-indicator {
  position: absolute;
  top: 3px;
  bottom: 3px;
  left: 3px;
  width: calc((100% - 6px) / var(--n, 2));
  border-radius: var(--radius-s);
  background: var(--surface-3);
  box-shadow: inset 0 0 0 1px var(--border-strong);
  transition: transform var(--dur-base) var(--ease-out);
}
.seg button {
  position: relative;
  border: 0;
  background: none;
  padding: 5px 12px;
  font-size: 12px;
  font-weight: 500;
  color: var(--text-secondary);
  cursor: pointer;
  transition: color var(--dur-fast);
}
.seg button:hover { color: var(--text-primary); }
.seg button.active { color: var(--accent); }
.seg button.partial { font-style: italic; }
.seg sup { color: var(--status-warning); margin-left: 1px; }

.timeline { display: flex; align-items: center; gap: 6px; }
.play {
  display: grid;
  place-items: center;
  width: 30px;
  height: 30px;
  border: 0;
  border-radius: 50%;
  background: var(--surface-3);
  color: var(--text-primary);
  cursor: pointer;
  transition: background var(--dur-fast), transform var(--dur-fast) var(--ease-out);
}
.play:hover { background: var(--border-strong); }
.play:active { transform: scale(0.9); }

/* scrubber: anos longos (produção) */
.scrub { display: flex; align-items: center; gap: 10px; }
.scrub-year { min-width: 40px; font-size: 15px; font-weight: 650; color: var(--accent); text-align: right; }
.scrub-track { position: relative; width: 300px; padding: 2px 0 14px; }
.scrub input {
  -webkit-appearance: none;
  appearance: none;
  width: 100%;
  height: 18px;
  margin: 0;
  background: transparent;
  cursor: pointer;
}
.scrub input::-webkit-slider-runnable-track {
  height: 4px;
  border-radius: 2px;
  background: linear-gradient(to right, var(--accent) calc(var(--p) * 100%), var(--surface-3) 0);
}
.scrub input::-moz-range-track { height: 4px; border-radius: 2px; background: var(--surface-3); }
.scrub input::-moz-range-progress { height: 4px; border-radius: 2px; background: var(--accent); }
.scrub input::-webkit-slider-thumb {
  -webkit-appearance: none;
  width: 14px;
  height: 14px;
  margin-top: -5px;
  border-radius: 50%;
  background: var(--text-primary);
  box-shadow: 0 0 0 3px var(--accent-soft);
  transition: transform var(--dur-fast) var(--ease-out);
}
.scrub input::-moz-range-thumb {
  width: 14px;
  height: 14px;
  border: 0;
  border-radius: 50%;
  background: var(--text-primary);
  box-shadow: 0 0 0 3px var(--accent-soft);
}
.scrub input:hover::-webkit-slider-thumb, .scrub input:focus-visible::-webkit-slider-thumb { transform: scale(1.25); }
.scrub input:focus-visible { outline: none; }
.scrub input:focus-visible::-webkit-slider-thumb { box-shadow: 0 0 0 3px var(--accent); }
.scrub-ticks { position: absolute; left: 7px; right: 7px; bottom: 0; height: 12px; pointer-events: none; }
.scrub-ticks span {
  position: absolute;
  left: calc(var(--x) * 100%);
  transform: translateX(-50%);
  font-size: 10px;
  color: var(--text-muted);
}

.soon { margin: 0; padding: 6px 12px; font-size: 13px; color: var(--text-secondary); }
.skeleton {
  width: 520px;
  height: 34px;
  border-radius: var(--radius-m);
  background: linear-gradient(90deg, var(--surface-2), var(--surface-3), var(--surface-2));
  background-size: 200% 100%;
  animation: shimmer 1.4s linear infinite;
}
@keyframes shimmer { to { background-position: -200% 0; } }

@media (max-width: 719px) {
  .dock { flex-wrap: wrap; justify-content: center; left: 8px; right: 8px; bottom: 8px; width: auto; max-width: none; }
  .divider { display: none; }
  .picker { width: 100%; }
  .scrub-track { width: min(240px, 60vw); }
  /* anos: ocupam a linha toda e encolhem (6 anos + ▶ não cabiam em 390px) */
  .timeline { width: 100%; }
  .years { flex: 1; min-width: 0; }
  .years button { padding: 5px 0; min-width: 0; }
}
</style>
