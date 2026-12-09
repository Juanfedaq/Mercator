# 0006 — Bilíngue PT/EN desde o início; idioma do código e da documentação

- **Status:** Aceito
- **Data:** 2026-12-09

## Decisão
- Site bilíngue PT/EN com `@nuxtjs/i18n` desde o primeiro componente. Nenhum texto de UI fica hardcoded.
- Nomes de países e produtos vêm de fontes oficiais nos dois idiomas quando houver, ou do registry.
- Código, identificadores e commits em **inglês**. Documentação interna (`docs/`, `CLAUDE.md`) em **português**.

## Consequências
- Toda PR de UI inclui as duas traduções. O CI checará chaves faltantes.
