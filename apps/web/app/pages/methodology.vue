<script setup lang="ts">
const { t } = useI18n()
useHead({ title: () => t('methodology.title') })
const { index } = useTrade()
const citation = (source: string) =>
  Object.values(index.value?.datasets ?? {}).find((d) => d.source === source)?.citation
const faoCitation = computed(() => citation('faostat'))
const usgsCitation = computed(() => citation('usgs-mcs'))
</script>

<template>
  <AppPanel>
    <template #eyebrow>Mercator</template>
    <template #title>{{ t('methodology.title') }}</template>

    <p class="lead">{{ t('methodology.lead') }}</p>
    <h2>{{ t('methodology.principles') }}</h2>
    <ul>
      <li>{{ t('methodology.p1') }}</li>
      <li>{{ t('methodology.p2') }}</li>
      <li>{{ t('methodology.p3') }}</li>
    </ul>
    <h2>{{ t('methodology.tradeTitle') }}</h2>
    <ul>
      <li>{{ t('methodology.trade1') }}</li>
      <li>{{ t('methodology.trade2') }}</li>
      <li>{{ t('methodology.trade3') }}</li>
      <li>{{ t('methodology.trade4') }}</li>
      <li>{{ t('methodology.trade5') }}</li>
    </ul>
    <p class="note">{{ t('methodology.license') }}</p>
    <h2 id="mirror">{{ t('methodology.mirrorTitle') }}</h2>
    <p>{{ t('methodology.mirror1') }}</p>
    <ul>
      <li>{{ t('methodology.mirror2') }}</li>
      <li>{{ t('methodology.mirror3') }}</li>
      <li>{{ t('methodology.mirror4') }}</li>
    </ul>

    <h2>{{ t('methodology.productionTitle') }}</h2>
    <ul>
      <li>{{ t('methodology.production1') }}</li>
      <li>{{ t('methodology.production2') }}</li>
    </ul>
    <p class="note">
      {{ t('methodology.production3') }}
      <span v-if="faoCitation" class="cite">{{ faoCitation }}</span>
    </p>
    <h2>{{ t('methodology.oilTitle') }}</h2>
    <ul>
      <li>{{ t('methodology.oil1') }}</li>
    </ul>
    <p class="note">{{ t('methodology.oil2') }}</p>
    <h2>{{ t('methodology.mineralsTitle') }}</h2>
    <ul>
      <li>{{ t('methodology.minerals1') }}</li>
      <li>{{ t('methodology.minerals2') }}</li>
    </ul>
    <p class="note">
      {{ t('methodology.minerals3') }}
      <span v-if="usgsCitation" class="cite">{{ usgsCitation }}</span>
    </p>
    <h2>{{ t('methodology.pricesTitle') }}</h2>
    <ul>
      <li>{{ t('methodology.prices1') }}</li>
      <li>{{ t('methodology.prices2') }}</li>
    </ul>
    <p class="note">{{ t('methodology.prices3') }}</p>
    <MethodologyTables />
    <h2>{{ t('methodology.mapTitle') }}</h2>
    <p>
      {{ t('methodology.map') }}
      <a href="https://www.naturalearthdata.com/" target="_blank" rel="noopener">Natural Earth ↗</a>
    </p>
  </AppPanel>
</template>

<style scoped>
.lead { margin-top: 0; color: var(--text-primary); }
h2 { margin: 20px 0 8px; font-size: 13px; letter-spacing: 0.08em; text-transform: uppercase; color: var(--text-muted); }
p, li { font-size: 14px; color: var(--text-secondary); }
ul { padding-left: 18px; }
li + li { margin-top: 6px; }
.note { font-size: 12px; color: var(--text-muted); }
.cite { display: block; margin-top: 4px; font-family: var(--font-mono, monospace); font-size: 11px; overflow-wrap: anywhere; }
a { color: var(--accent); text-decoration: none; }
a:hover { text-decoration: underline; }
</style>
