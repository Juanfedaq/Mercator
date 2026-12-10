# apps/web — convenções do site (Nuxt 4)

Base: [ADR 0008](../../docs/decisions/0008-app-shell-motion-dark-design.md) e [docs/design.md](../../docs/design.md).

## Estrutura
- `app/layouts/default.vue`: o **mapa nunca desmonta**. Toda tela nova é um **painel** (`<AppPanel>`)
  numa rota em `app/pages/`, nunca uma página cheia.
- `app/components/WorldMap.vue`: projeção fixa em 1000 unidades. A câmera é o `viewBox`.
  As áreas cobertas pela UI (barra, painel, folha mobile) ficam em `insets()`: se mudar o tamanho
  da barra ou do painel, atualize ali.
- `app/composables/`: `useLayer` (camada na URL), `useCountries` (ISO numérico → ISO3, nomes).

## Regras
- Todo texto visível vem de `i18n/locales/{pt,en}.json`, sempre os dois no mesmo commit.
- Cores, durações e raios **só via tokens** de `app/assets/css/tokens.css`. Nada de hex solto em componente
  (exceção documentada: gradiente do oceano no WorldMap).
- Cores de dados vêm da paleta validada (skill `dataviz`). Cor nova de dado exige rodar o validador.
- Animações usam `--dur-*` e `--ease-*`, e as que são feitas em JS respeitam `prefers-reduced-motion`.
- Todo componente que exibe um número recebe também o `dataset_id` e renderiza o link de fonte
  (componente único `<SourceLink>`, a criar na Fase 1).
- Estado da visualização fica na URL (query params), nunca só em memória.
- `public/data/` e `public/geo/` são gerados. Não editar à mão.
- Testes de interface ficam em `/e2e` (raiz do repo) e rodam sobre o build: seletores por papel/rótulo acessível
  (`getByRole`) ou pelos atributos estáveis do mapa (`path.country[data-key="<M49>"]`). Ver docs/operations.md.
