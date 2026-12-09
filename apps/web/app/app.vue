<script setup lang="ts">
const { t } = useI18n()
useHead({ titleTemplate: (title) => (title ? `${title} · Mercator` : `Mercator — ${t('app.tagline')}`) })
</script>

<template>
  <NuxtLayout>
    <NuxtPage />
  </NuxtLayout>
</template>
