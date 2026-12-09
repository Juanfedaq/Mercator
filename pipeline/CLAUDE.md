# pipeline — convenções do ETL (Python 3.13 + DuckDB, gerenciado com uv)

## Comandos (dentro de `pipeline/`)
- `uv run mercator fetch comtrade --years 2020-2024 [--refresh]`: baixa (pula o que já tem manifesto)
- `uv run mercator build`: carrega os manifestos mais recentes no DuckDB (`data/work/`) e publica o JSON do site
- `uv run mercator check`: valida registry e manifestos (roda no CI)
- `uv run pytest` · `uv run ruff check` · `uv run ruff format`

## Estrutura
- `src/mercator_pipeline/paths.py`: todos os caminhos do repo. Não monte caminhos à mão.
- `manifest.py`: `store_raw(...)` é o **único** jeito de gravar um bruto: grava em `data/raw/`,
  escreve o manifesto em `data/manifests/` e remove parâmetros com cara de segredo.
- `registry.py`: lê e valida `registry/sources.yaml`.
- `sources/<id>/`: um conector por fonte (`connector.py` fetch, `normalize.py`, `publish.py`).
- `build.py`: orquestra normalize + publish e escreve `index.json` (produtos, anos, datasets).

## Regras
- `fetch` nunca altera o bruto. `normalize` produz as tabelas canônicas (ver `docs/architecture.md`)
  com `dataset_id` em cada linha.
- `publish` gera JSON fatiado em `apps/web/public/data/`; o `build` valida tudo contra `schema/` (`validate.py`)
  e falha se algum `dataset_id` publicado não estiver em `index.datasets`. Mudou o formato → atualize o schema junto.
- Chaves de API só via variáveis de ambiente (`python-dotenv` lê o `.env` da raiz). Nunca em logs, manifestos ou URLs.
- Toda fonte nova segue a skill `add-source`.
