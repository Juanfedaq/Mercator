<script setup lang="ts">
// Painel lateral sobre o mapa: toda "página" do Mercator usa este contêiner (ADR 0008).
const { t } = useI18n()
const route = useRoute()
const localePath = useLocalePath()
const id = useId()
const heading = ref<HTMLElement>()

function close() {
  navigateTo(localePath({ name: 'index', query: route.query }))
}
function onKey(e: KeyboardEvent) {
  if (e.key === 'Escape') close()
}
onMounted(() => {
  window.addEventListener('keydown', onKey)
  heading.value?.focus({ preventScroll: true })
})
onBeforeUnmount(() => window.removeEventListener('keydown', onKey))
</script>

<template>
  <aside class="panel glass" :aria-labelledby="id">
    <header class="head">
      <div>
        <p class="eyebrow"><slot name="eyebrow" /></p>
        <h1 :id="id" ref="heading" tabindex="-1"><slot name="title" /></h1>
      </div>
      <button class="close" :aria-label="t('nav.close')" @click="close">
        <svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true">
          <path d="M4 4l8 8M12 4l-8 8" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" />
        </svg>
      </button>
    </header>
    <div class="body">
      <slot />
    </div>
  </aside>
</template>

<style scoped>
.panel {
  position: fixed;
  z-index: 10;
  top: calc(16px + var(--bar-height) + 16px);
  right: 16px;
  bottom: var(--dock-clearance);
  width: var(--panel-width);
  display: flex;
  flex-direction: column;
  border-radius: var(--radius-l);
  overflow: hidden;
}
/* Painel grande: sem backdrop-filter (medido: o desfoque de uma área desse tamanho dobrava as travadas do hover
   no mapa com o painel aberto). Fundo quase opaco no lugar; o vidro fica para barra, dock e tooltip. */
.panel.glass {
  background: rgb(15 19 27 / 0.94);
  backdrop-filter: none;
  -webkit-backdrop-filter: none;
}
.head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  padding: 20px 20px 16px;
  border-bottom: 1px solid var(--border);
}
.eyebrow {
  margin: 0 0 4px;
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: var(--text-muted);
}
h1 { margin: 0; font-size: 24px; font-weight: 650; line-height: 1.2; outline: none; }
.close {
  flex: none;
  display: grid;
  place-items: center;
  width: 32px;
  height: 32px;
  border: 0;
  border-radius: var(--radius-s);
  background: transparent;
  color: var(--text-secondary);
  cursor: pointer;
  transition: background var(--dur-fast), color var(--dur-fast), transform var(--dur-fast);
}
.close:hover { background: var(--surface-3); color: var(--text-primary); }
.close:active { transform: scale(0.92); }
.body {
  flex: 1;
  overflow-y: auto;
  padding: 16px 20px 24px;
  scrollbar-width: thin;
  scrollbar-color: var(--border-strong) transparent;
}

@media (max-width: 720px) {
  .panel { top: auto; left: 8px; right: 8px; bottom: 8px; width: auto; max-height: 62vh; }
}
</style>
