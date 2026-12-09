---
name: add-source
description: Adicionar uma nova fonte de dados ao Mercator (registry, ficha, conector, manifesto). Use quando o usuário pedir para incluir/integrar uma nova fonte de dados.
---

# Adicionar uma fonte de dados

1. **Confirme que é primária e oficial** (ADR 0002). Se for derivada, pare e discuta com o usuário.
2. **Pesquise na origem**: homepage, documentação da API, licença, limites, cobertura. Leia as
   páginas oficiais, não responda de memória. Anote as URLs consultadas.
3. **Registry**: adicione a entrada em `registry/sources.yaml` (id em kebab-case, `layer`, `kind`, `license` (texto) e `terms` (código: cc-by-4.0 | cc0-1.0 | public-domain | attribution | unverified; vira o rótulo traduzido na /metodologia), `auth_env`).
4. **Ficha**: copie `docs/sources/_template.md` para `docs/sources/<id>.md` e preencha todas as
   seções. Em "Armadilhas conhecidas", registre o que for descobrindo.
5. **Segredos**: se precisar de chave, adicione a variável a `.env.example` (sem valor) e peça ao
   usuário para preenchê-la no `.env`. Nunca peça a chave no chat.
6. **Conector**: `pipeline/sources/<id>/` com `fetch` (grava bruto + manifesto) e `normalize`
   (tabela canônica com `dataset_id`).
7. **Commodities**: se a fonte cobrir commodities do registry, preencha os códigos em `registry/commodities.yaml`.
8. **Teste**: rode o fetch de uma fatia pequena, confira o manifesto e se a `public_url` abre no navegador.
9. **ADR**: só se a fonte exigir uma decisão nova (ex.: tratamento especial de dados).
