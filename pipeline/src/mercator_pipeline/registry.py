"""Leitura e validação do registry/ — a fonte única de verdade (ADR 0007)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

from . import paths

LAYERS = {"trade", "production", "prices"}
KINDS = {"primary", "derived"}
TERMS = {"cc-by-4.0", "cc0-1.0", "public-domain", "attribution", "unverified"}


@dataclass(frozen=True)
class Source:
    id: str
    name: str
    publisher: str
    layer: str
    kind: str
    homepage: str
    license: str
    doc: str
    terms: str = "unverified"
    auth_env: tuple[str, ...] = ()


def load_sources(path: Path = paths.REGISTRY / "sources.yaml") -> dict[str, Source]:
    raw = yaml.safe_load(path.read_text())["sources"]
    out: dict[str, Source] = {}
    for item in raw:
        src = Source(
            id=item["id"],
            name=item["name"],
            publisher=item["publisher"],
            layer=item["layer"],
            kind=item["kind"],
            homepage=item["homepage"],
            license=item["license"],
            doc=item["doc"],
            terms=item.get("terms", "unverified"),
            auth_env=tuple(item.get("auth_env", [])),
        )
        out[src.id] = src
    return out


def validate_sources(sources: dict[str, Source], root: Path = paths.ROOT) -> list[str]:
    """Retorna a lista de problemas (vazia = ok)."""
    problems = []
    for s in sources.values():
        if s.layer not in LAYERS:
            problems.append(f"{s.id}: layer inválida {s.layer!r}")
        if s.kind not in KINDS:
            problems.append(f"{s.id}: kind inválido {s.kind!r}")
        if s.terms not in TERMS:
            problems.append(f"{s.id}: terms inválido {s.terms!r}")
        if not (root / s.doc).is_file():
            problems.append(f"{s.id}: ficha ausente em {s.doc}")
    return problems
