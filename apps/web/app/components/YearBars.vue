<script setup lang="ts">
// Barras anuais (dataviz: barras finas, topo arredondado de 4px ancorado na base, 2px de respiro,
// tooltip por barra, hit target da coluna inteira). Clicar escolhe o ano, se `selectable`.
const props = withDefaults(
  defineProps<{
    years: number[]
    values: (number | null)[]
    selected?: number
    format: (v: number) => string
    label: string
    height?: number
    selectable?: boolean
  }>(),
  { height: 96, selectable: true, selected: undefined },
)
const emit = defineEmits<{ select: [year: number] }>()
const { t } = useI18n()

const max = computed(() => Math.max(1, ...props.values.map((v) => v ?? 0)))
const hover = ref<number | null>(null)
const shown = computed(() => (hover.value ?? props.years.indexOf(props.selected ?? -1)))
const tipValue = computed(() => {
  const v = props.values[shown.value]
  return v == null ? t('insight.noData') : props.format(v)
})
</script>

<template>
  <figure class="ybars" :style="{ '--h': `${height}px`, '--n': years.length }">
    <figcaption class="head">
      <span>{{ label }}</span>
      <span v-if="shown >= 0" class="readout num">
        <strong>{{ years[shown] }}</strong> {{ tipValue }}
      </span>
    </figcaption>
    <div class="plot" role="group" :aria-label="label" @pointerleave="hover = null">
      <button
        v-for="(y, i) in years"
        :key="y"
        type="button"
        class="col"
        :class="{ on: y === selected, empty: values[i] == null }"
        :aria-pressed="y === selected"
        :aria-label="`${y}: ${values[i] == null ? t('insight.noData') : format(values[i]!)}`"
        :tabindex="selectable ? 0 : -1"
        :disabled="!selectable"
        @pointerenter="hover = i"
        @focus="hover = i"
        @blur="hover = null"
        @click="selectable && emit('select', y)"
      >
        <span class="bar" :style="{ '--v': (values[i] ?? 0) / max, '--i': i }" />
      </button>
    </div>
    <div class="axis num" aria-hidden="true">
      <span>{{ years[0] }}</span>
      <span>{{ years.at(-1) }}</span>
    </div>
  </figure>
</template>

<style scoped>
.ybars { margin: 12px 0 0; }
.head { display: flex; justify-content: space-between; gap: 8px; margin-bottom: 6px; font-size: 11px; color: var(--text-muted); }
.readout { color: var(--text-secondary); }
.readout strong { color: var(--text-primary); font-weight: 600; margin-right: 4px; }
.plot {
  display: grid;
  grid-template-columns: repeat(var(--n), 1fr);
  align-items: end;
  height: var(--h);
  border-bottom: 1px solid var(--border-strong);
}
.col {
  height: 100%;
  display: flex;
  align-items: flex-end;
  justify-content: center;
  padding: 0 1px; /* 2px de respiro entre barras */
  border: 0;
  background: none;
  cursor: pointer;
}
.col:disabled { cursor: default; }
.col:focus-visible { outline: 1px solid var(--accent); outline-offset: -1px; border-radius: 2px; }
.bar {
  width: 100%;
  max-width: 28px; /* poucos anos (USGS): barras finas, não blocos */
  height: calc(var(--v) * 100%);
  min-height: 1px;
  border-radius: 4px 4px 0 0;
  background: var(--bar-color, var(--series-2)); /* produção = série 2; comércio passa --bar-color: var(--series-1) */
  opacity: 0.45;
  transform-origin: bottom;
  animation: grow var(--dur-slow) var(--ease-out) both;
  animation-delay: calc(var(--i) * 12ms);
  transition: height var(--dur-slow) var(--ease-out), opacity var(--dur-fast);
}
@keyframes grow { from { transform: scaleY(0); } }
.col:hover .bar { opacity: 0.8; }
.col.on .bar { opacity: 1; background: var(--accent); }
.col.empty .bar { background: var(--border-strong); }
.axis { display: flex; justify-content: space-between; margin-top: 4px; font-size: 10px; color: var(--text-muted); }
</style>
