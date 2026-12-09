"""Caminhos canônicos do repositório. Todo o pipeline resolve pastas por aqui."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
REGISTRY = ROOT / "registry"
DATA = ROOT / "data"
RAW = DATA / "raw"  # brutos imutáveis (fora do git)
MANIFESTS = DATA / "manifests"  # proveniência (no git)
DOCS_SOURCES = ROOT / "docs" / "sources"
SCHEMA = ROOT / "schema"
WEB_DATA = ROOT / "apps" / "web" / "public" / "data"  # saída publicada (gerada)
