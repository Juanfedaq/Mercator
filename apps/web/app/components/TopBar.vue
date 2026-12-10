<script setup lang="ts">
const { t, locale, locales } = useI18n()
const localePath = useLocalePath()
const switchLocalePath = useSwitchLocalePath()
const route = useRoute()
const layer = useLayer()
const activeIndex = computed(() => LAYERS.indexOf(layer.value))
const { show } = usePalette()
</script>

<template>
  <header class="bar glass">
    <NuxtLink class="brand" :to="localePath({ name: 'index', query: route.query })">
      <img src="/favicon.svg" alt="" width="26" height="26" />
      <span class="brand-text">
        <strong>{{ t('app.name') }}</strong>
        <small>{{ t('app.tagline') }}</small>
      </span>
    </NuxtLink>

    <div class="layers" role="radiogroup" :aria-label="t('layer.label')">
      <span class="indicator" :style="{ transform: `translateX(${activeIndex * 100}%)` }" />
      <button
        v-for="l in LAYERS"
        :key="l"
        role="radio"
        :aria-checked="layer === l"
        :class="{ active: layer === l }"
        @click="layer = l"
      >
        {{ t(`layer.${l}`) }}
      </button>
    </div>

    <nav class="actions">
      <button class="search" type="button" aria-haspopup="dialog" :aria-label="t('nav.search')" @click="show">
        <svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><circle cx="7" cy="7" r="4.5" fill="none" stroke="currentColor" stroke-width="1.5" /><path d="m10.5 10.5 3 3" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" /></svg>
        <span class="search-label">{{ t('nav.search') }}</span>
        <kbd aria-hidden="true">/</kbd>
      </button>
      <NuxtLink class="link" :to="localePath({ name: 'methodology', query: route.query })">
        {{ t('nav.methodology') }}
      </NuxtLink>
      <div class="langs" :aria-label="t('nav.language')">
        <NuxtLink
          v-for="l in locales"
          :key="l.code"
          :to="switchLocalePath(l.code)"
          :class="{ active: l.code === locale }"
          :hreflang="l.language"
        >
          {{ l.code.toUpperCase() }}
        </NuxtLink>
      </div>
    </nav>
  </header>
</template>

<style scoped>
.search {
  display: flex;
  align-items: center;
  gap: 8px;
  height: 32px;
  padding: 0 8px 0 10px;
  border: 0;
  border-radius: var(--radius-m);
  background: var(--surface-1);
  box-shadow: inset 0 0 0 1px var(--border);
  color: var(--text-secondary);
  font: inherit;
  font-size: 13px;
  cursor: pointer;
  transition: color var(--dur-fast), box-shadow var(--dur-fast);
}
.search:hover { color: var(--text-primary); box-shadow: inset 0 0 0 1px var(--border-strong); }
.search kbd {
  font-family: var(--font-mono);
  font-size: 10px;
  padding: 1px 6px;
  border-radius: var(--radius-s);
  color: var(--text-muted);
  box-shadow: inset 0 0 0 1px var(--border-strong);
}
@media (max-width: 719px) {
  .search { padding: 0 9px; }
  .search-label, .search kbd { display: none; }
}
.bar {
  position: fixed;
  top: 16px;
  left: 16px;
  right: 16px;
  height: var(--bar-height);
  z-index: 20;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 0 10px 0 14px;
  border-radius: var(--radius-l);
  animation: drop-in var(--dur-slow) var(--ease-out) both;
}
@keyframes drop-in {
  from { opacity: 0; transform: translateY(-12px); }
}

.brand {
  display: flex;
  align-items: center;
  gap: 10px;
  text-decoration: none;
}
.brand-text { display: flex; flex-direction: column; line-height: 1.15; }
.brand-text strong { font-size: 15px; letter-spacing: 0.01em; }
.brand-text small { font-size: 11px; color: var(--text-muted); }

/* controle segmentado com indicador deslizante */
.layers {
  position: relative;
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  padding: 4px;
  border-radius: var(--radius-m);
  background: var(--surface-1);
  box-shadow: inset 0 0 0 1px var(--border);
}
.indicator {
  position: absolute;
  top: 4px;
  bottom: 4px;
  left: 4px;
  width: calc((100% - 8px) / 3);
  border-radius: var(--radius-s);
  background: var(--surface-3);
  box-shadow: inset 0 0 0 1px var(--border-strong);
  transition: transform var(--dur-base) var(--ease-out);
}
.layers button {
  position: relative;
  border: 0;
  background: none;
  padding: 6px 16px;
  border-radius: var(--radius-s);
  font-size: 13px;
  font-weight: 500;
  color: var(--text-secondary);
  cursor: pointer;
  transition: color var(--dur-fast) var(--ease-out);
}
.layers button:hover { color: var(--text-primary); }
.layers button.active { color: var(--accent); }

.actions { display: flex; align-items: center; gap: 14px; }
.link {
  font-size: 13px;
  color: var(--text-secondary);
  text-decoration: none;
  transition: color var(--dur-fast) var(--ease-out);
}
.link:hover, .link.router-link-active { color: var(--text-primary); }
.langs {
  display: flex;
  gap: 2px;
  padding: 3px;
  border-radius: var(--radius-s);
  background: var(--surface-1);
}
.langs a {
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.06em;
  padding: 4px 8px;
  border-radius: 4px;
  color: var(--text-muted);
  text-decoration: none;
  transition: color var(--dur-fast), background var(--dur-fast);
}
.langs a:hover { color: var(--text-primary); }
.langs a.active { color: var(--text-primary); background: var(--surface-3); }

@media (max-width: 720px) {
  .bar { gap: 8px; padding: 0 6px 0 10px; }
  .brand-text, .link { display: none; }
  .layers button { padding: 6px 9px; font-size: 12px; }
  .actions { gap: 0; }
  /* no celular só aparece o idioma para o qual dá para trocar: os dois juntos não cabiam na barra */
  .langs a.active { display: none; }
}
/* Android pequeno (360px): o "EN" saía da tela */
@media (max-width: 380px) {
  .bar { left: 8px; right: 8px; gap: 6px; padding: 0 4px 0 8px; }
  .layers button { padding: 6px 7px; }
}
</style>
