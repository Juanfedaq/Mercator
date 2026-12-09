<script setup lang="ts">
// Regra nº 1 do projeto: todo número exibido mostra a fonte, a data da coleta e um link de verificação.
const props = defineProps<{ datasetId?: string; verifyUrl?: string }>()
const { t, locale } = useI18n()
const { index, dataset } = useTrade()
const ds = computed(() => dataset(props.datasetId))
const src = computed(() => (ds.value ? index.value?.sources[ds.value.source] : undefined))
</script>

<template>
  <p v-if="ds" class="source">
    <span>{{ t('source.label') }}:
      <a :href="src?.homepage" target="_blank" rel="noopener">{{ src?.name ?? ds.source }}</a></span>
    <span class="sep">·</span>
    <span>{{ t('source.retrieved', { date: formatDate(ds.retrieved_at, locale) }) }}</span>
    <span class="sep">·</span>
    <a class="verify" :href="verifyUrl ?? ds.public_url" target="_blank" rel="noopener" :title="ds.title">
      {{ t('source.verify') }} ↗
    </a>
  </p>
</template>

<style scoped>
.source {
  display: flex;
  flex-wrap: wrap;
  gap: 2px 6px;
  margin: 10px 0 0;
  font-size: 11px;
  color: var(--text-muted);
}
a { color: var(--text-secondary); text-decoration: none; transition: color var(--dur-fast); }
a:hover { color: var(--text-primary); text-decoration: underline; }
.verify { color: var(--accent); }
.sep { opacity: 0.5; }
</style>
