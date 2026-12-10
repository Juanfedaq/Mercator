<script setup lang="ts">
const { t } = useI18n()
const localeHead = useLocaleHead()
// lang no <html>: leitores de tela e buscadores pronunciam/indexam no idioma certo
useHead({ htmlAttrs: { lang: () => localeHead.value.htmlAttrs.lang } })
useHead({ titleTemplate: (title) => (title ? `${title} · Mercator` : `Mercator — ${t('app.tagline')}`) })
</script>

<template>
  <NuxtLayout>
    <NuxtPage />
  </NuxtLayout>
</template>
