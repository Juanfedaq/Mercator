<script setup lang="ts">
// Visão mundial: o cartão de insight. Os limites da legenda vêm do layout (mesmos do mapa).
const breaks = inject<Ref<number[]>>('mapBreaks', ref([]))
const layer = useLayer()
</script>

<template>
  <InsightCard v-if="layer === 'trade'" :breaks="breaks" />
  <div v-else />
</template>
