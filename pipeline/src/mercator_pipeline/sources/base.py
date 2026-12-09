"""Interface que todo conector implementa (ver skill .claude/skills/add-source)."""

from __future__ import annotations

from typing import Protocol

import duckdb

from ..manifest import Manifest


class Connector(Protocol):
    source_id: str

    def fetch(self, **params: object) -> list[Manifest]:
        """Baixa os brutos, grava em data/raw/ via manifest.store_raw e devolve os manifestos."""
        ...

    def normalize(self, manifest: Manifest, con: duckdb.DuckDBPyConnection) -> None:
        """Lê o bruto do manifesto e insere linhas na tabela canônica, com dataset_id."""
        ...
