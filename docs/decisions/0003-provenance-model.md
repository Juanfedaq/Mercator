# 0003 — Modelo de proveniência: dataset_id e manifestos

- **Status:** Aceito
- **Data:** 2026-12-09

## Contexto
Requisito central: toda informação exibida deve ter um link para a fonte primária.

## Decisão
- Cada extração gera um **manifesto** `data/manifests/<dataset_id>.json`, versionado no git:
  ```json
  {
    "dataset_id": "comtrade:annual-hs2-2023:2026-12-09",
    "source_id": "comtrade",
    "title": "Annual trade, HS2, 2023",
    "query": { "endpoint": "...", "params": { } },
    "public_url": "link que um humano pode abrir para conferir",
    "retrieved_at": "2026-12-09T13:00:00Z",
    "files": [{ "path": "data/raw/comtrade/...", "sha256": "...", "bytes": 0 }],
    "license": "ver registry/sources.yaml"
  }
  ```
- Todo registro canônico e todo JSON publicado carrega `dataset_id`.
- Os brutos (`data/raw/`) ficam fora do git, mas são reprodutíveis a partir do manifesto.
- Chaves de API **nunca** entram no manifesto nem na `public_url`.
- O CI recusa publicar um registro cujo `dataset_id` não tenha manifesto.

## Consequências
- A UI sempre consegue mostrar "Fonte: X, consultado em D ↗".
- A página `/metodologia` lista todos os manifestos publicados.
