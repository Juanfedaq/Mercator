# pipeline — convenções do ETL (Python + DuckDB)

_Será detalhado no scaffold do pipeline (Fase 0)._

- Um conector por fonte em `sources/<id>/`, com as etapas `fetch` → `normalize`.
- `fetch` nunca altera o bruto: grava em `data/raw/<id>/` e escreve o manifesto em `data/manifests/`.
- `normalize` produz as tabelas canônicas (ver `docs/architecture.md`) com `dataset_id` em cada linha.
- `publish` gera os JSON fatiados para `apps/web/public/data/` e valida contra `schema/`.
- Chaves de API só via variáveis de ambiente. Nunca em logs, manifestos ou URLs públicas.
