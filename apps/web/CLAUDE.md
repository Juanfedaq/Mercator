# apps/web — convenções do site (Nuxt)

_Será detalhado no scaffold do Nuxt (Fase 0)._

- Todo texto visível vem de `i18n` (PT e EN no mesmo commit).
- Todo componente que exibe um número recebe também o `dataset_id` e renderiza o link de fonte
  (componente único `<SourceLink>`, a criar).
- Estado da visualização na URL (query params), nunca só em memória.
- Dados vêm de `public/data/` (gerado pelo pipeline). Não editar à mão.
