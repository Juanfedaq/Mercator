<script setup lang="ts">
// Controles da visão (produto, fluxo, ano). Tudo vive na URL via useTrade().set().
const { t, locale } = useI18n()
const layer = useLayer()
const { index, product, year, flow, set, isPartial } = useTrade()
const lang = computed(() => (locale.value === 'en' ? 'en' : 'pt'))

const years = computed(() => product.value?.years ?? [])
const yearIndex = computed(() => Math.max(0, years.value.indexOf(year.value ?? 0)))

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
  }, 1600)
}
watch(() => product.value?.hs, stop)
onBeforeUnmount(stop)
</script>

<template>
  <div class="dock glass" role="group" :aria-label="t('dock.label')">
    <template v-if="layer !== 'production' && index">
      <div class="products" role="radiogroup" :aria-label="t('dock.product')">
        <button
          v-for="p in index.products"
          :key="p.hs"
          role="radio"
          :aria-checked="p.hs === product?.hs"
          :class="{ active: p.hs === product?.hs }"
          :title="p.official ?? ''"
          @click="set({ hs: p.hs })"
        >
          {{ p.name[lang] }}
        </button>
      </div>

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

      <div class="timeline">
        <button class="play" :aria-label="playing ? t('dock.pause') : t('dock.play')" @click="play">
          <svg v-if="!playing" viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><path d="M4 2.5v11l9-5.5z" fill="currentColor" /></svg>
          <svg v-else viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><path d="M4 3h3v10H4zM9 3h3v10H9z" fill="currentColor" /></svg>
        </button>
        <div class="years seg" role="radiogroup" :aria-label="t('dock.year')" :style="{ '--n': years.length }">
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

    <p v-else-if="layer === 'production'" class="soon">{{ t('dock.soon') }}</p>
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

.products { display: flex; gap: 4px; min-width: 0; overflow-x: auto; scrollbar-width: none; }
.products button {
  flex: none;
  border: 0;
  padding: 7px 12px;
  border-radius: var(--radius-s);
  background: transparent;
  color: var(--text-secondary);
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: background var(--dur-fast), color var(--dur-fast), transform var(--dur-fast) var(--ease-out);
}
.products button:hover { background: var(--surface-3); color: var(--text-primary); }
.products button:active { transform: scale(0.96); }
.products button.active { background: var(--accent-soft); color: var(--accent); }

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
  .products { width: 100%; }
}
</style>
