# pipeline — convenções do ETL (Python 3.13 + DuckDB, gerenciado com uv)

## Comandos (dentro de `pipeline/`)
- `uv run mercator check`: valida registry e manifestos (roda no CI)
- `uv run pytest` · `uv run ruff check` · `uv run ruff format`

## Estrutura
- `src/mercator_pipeline/paths.py`: todos os caminhos do repo. Não monte caminhos à mão.
- `manifest.py`: `store_raw(...)` é o **único** jeito de gravar um bruto: grava em `data/raw/`,
  escreve o manifesto em `data/manifests/` e remove parâmetros com cara de segredo.
- `registry.py`: lê e valida `registry/sources.yaml`.
- `sources/<id>/`: um conector por fonte, implementando `sources/base.py::Connector`.

## Regras
- `fetch` nunca altera o bruto. `normalize` produz as tabelas canônicas (ver `docs/architecture.md`)
  com `dataset_id` em cada linha.
- `publish` gera JSON fatiado em `apps/web/public/data/` e valida contra `schema/`.
- Chaves de API só via variáveis de ambiente (`python-dotenv` lê o `.env` da raiz). Nunca em logs, manifestos ou URLs.
- Toda fonte nova segue a skill `add-source`.
