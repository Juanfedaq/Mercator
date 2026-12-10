<script setup lang="ts">
// Visão mundial: cartão da camada ativa. Os limites da legenda vêm do layout (mesmos do mapa).
const breaks = inject<Ref<number[]>>('mapBreaks', ref([]))
const layer = useLayer()
</script>

<template>
  <Transition name="fade" mode="out-in">
    <InsightCard v-if="layer === 'trade'" :breaks="breaks" />
    <ProductionCard v-else-if="layer === 'production'" :breaks="breaks" />
    <PricesDashboard v-else-if="layer === 'prices'" />
    <div v-else />
  </Transition>
</template>
