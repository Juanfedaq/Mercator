<script setup lang="ts">
// Tooltip que segue o cursor. Na Fase 1 ganha valor + <SourceLink> (todo número com fonte).
const props = defineProps<{
  shape?: { iso3?: string; name: string }
  x: number
  y: number
}>()
const countryName = useCountryName()
const name = computed(() => (props.shape ? countryName(props.shape.iso3, props.shape.name) : ''))

// Mantém o tooltip dentro da tela: vira para a esquerda perto da borda direita.
const flip = computed(() => import.meta.client && props.x > window.innerWidth - 240)
</script>

<template>
  <Transition name="fade">
    <div
      v-if="shape"
      class="tooltip glass"
      :class="{ flip }"
      :style="{ transform: `translate3d(${x}px, ${y}px, 0)` }"
      aria-hidden="true"
    >
      <div class="head">
        <span class="name">{{ name }}</span>
        <span v-if="shape.iso3" class="mono code">{{ shape.iso3 }}</span>
      </div>
      <slot :iso3="shape.iso3" />
    </div>
  </Transition>
</template>

<style scoped>
.tooltip {
  position: fixed;
  left: 0;
  top: 0;
  z-index: 50;
  pointer-events: none;
  padding: 8px 12px;
  min-width: 160px;
  border-radius: var(--radius-m);
  margin: 16px 0 0 16px;
  white-space: nowrap;
  transition: opacity var(--dur-fast) var(--ease-out), translate var(--dur-base) var(--ease-out);
}
.tooltip.flip { translate: calc(-100% - 32px) 0; }
.head { display: flex; align-items: baseline; justify-content: space-between; gap: 10px; }
.name { font-weight: 600; }
.code { color: var(--text-muted); }
</style>
