<script setup lang="ts">
// ADR 0008: o mapa vive aqui e nunca desmonta; as páginas são painéis sobre ele.
const route = useRoute()
const localePath = useLocalePath()
const routeBaseName = useRouteBaseName()

const selected = computed(() => {
  const iso3 = route.params.iso3
  return typeof iso3 === 'string' ? iso3.toUpperCase() : undefined
})
const panelOpen = computed(() => routeBaseName(route) !== 'index')

function onSelect(iso3: string) {
  navigateTo(localePath({ name: 'country-iso3', params: { iso3 }, query: route.query }))
}
</script>

<template>
  <div class="shell">
    <WorldMap :selected="selected" :panel-open="panelOpen" @select="onSelect" />
    <TopBar />
    <slot />
    <a class="credits" href="https://www.naturalearthdata.com/" target="_blank" rel="noopener">
      Natural Earth ↗
    </a>
  </div>
</template>

<style scoped>
.shell {
  position: fixed;
  inset: 0;
}
.credits {
  position: fixed;
  left: 16px;
  bottom: 12px;
  font-size: 11px;
  color: var(--text-muted);
  text-decoration: none;
  transition: color var(--dur-fast) var(--ease-out);
}
.credits:hover { color: var(--text-secondary); }
</style>
