"""Validação contra schema/ (JSON Schema 2020-12) e checagem de proveniência do que é publicado.

- Manifestos: schema/manifest.schema.json.
- Publicado (apps/web/public/data): index, fatias de comércio, produção e preços, cada um com seu schema.
- Proveniência (ADR 0003): todo dataset_id citado num arquivo publicado precisa existir em index.datasets.
- Perfil (profile/): cada capítulo × fluxo × ano de um país precisa ter dataset em profile/index.json (ds), e cada
  um desses datasets, metadados em profile/index.json (datasets).
"""

from __future__ import annotations

import json
from collections.abc import Iterator
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

from . import paths


def _registry() -> Registry:
    resources = []
    for f in paths.SCHEMA.glob("*.schema.json"):
        doc = json.loads(f.read_text())
        res = Resource.from_contents(doc)
        resources += [(doc["$id"], res), (f.name, res)]
    return Registry().with_resources(resources)


_REG: Registry | None = None


def validator(name: str) -> Draft202012Validator:
    global _REG
    _REG = _REG or _registry()
    schema = json.loads((paths.SCHEMA / name).read_text())
    return Draft202012Validator(schema, registry=_REG, format_checker=FormatChecker())


def _errors(v: Draft202012Validator, data: object, label: str) -> Iterator[str]:
    for e in sorted(v.iter_errors(data), key=lambda e: list(e.path))[:5]:
        where = "/".join(str(p) for p in e.path) or "(raiz)"
        yield f"{label}: {where}: {e.message[:160]}"


def validate_manifests(folder: Path = paths.MANIFESTS) -> list[str]:
    v = validator("manifest.schema.json")
    out: list[str] = []
    for f in sorted(folder.glob("*.json")):
        out += _errors(v, json.loads(f.read_text()), f"manifesto {f.name}")
    return out


def validate_published(root: Path = paths.WEB_DATA) -> list[str]:
    """Problemas no que o site lê (vazio = ok). Sem index.json = nada publicado ainda."""
    idx_file = root / "index.json"
    if not idx_file.is_file():
        return []
    index = json.loads(idx_file.read_text())
    out = list(_errors(validator("index.schema.json"), index, "index.json"))
    known = set(index.get("datasets", {}))
    cited: dict[str, str] = {}

    v = validator("trade-slice.schema.json")
    for f in sorted((root / "trade").glob("*/*.json")):
        d = json.loads(f.read_text())
        rel = f.relative_to(root).as_posix()
        out += _errors(v, d, rel)
        for fl in d.get("flows", {}).values():
            for ds in [fl.get("dataset_id", ""), *fl.get("mirror", {}).get("dataset_ids", [])]:
                cited.setdefault(ds, rel)

    v = validator("production.schema.json")
    for f in sorted((root / "production").glob("*.json")):
        d = json.loads(f.read_text())
        rel = f.relative_to(root).as_posix()
        out += _errors(v, d, rel)
        for ds in [d.get("dataset_id", ""), *d.get("ds", [])]:
            cited.setdefault(ds, rel)

    if (root / "prices.json").is_file():
        d = json.loads((root / "prices.json").read_text())
        out += _errors(validator("prices.schema.json"), d, "prices.json")
        cited.setdefault(d.get("dataset_id", ""), "prices.json")

    for ds, rel in cited.items():
        if ds not in known:
            out.append(f"{rel}: dataset_id {ds!r} sem entrada em index.datasets (proveniência)")
    return out + _validate_profile(root)


def _validate_profile(root: Path) -> list[str]:
    pidx = root / "profile" / "index.json"
    if not pidx.is_file():
        return []
    out: list[str] = []
    idx = json.loads(pidx.read_text())
    out += _errors(validator("profile-index.schema.json"), idx, "profile/index.json")
    known = set(idx.get("datasets", {}))
    ds = idx.get("ds", {})
    for d in [idx.get("names_dataset_id", "")] + [
        i for f in ds.values() for y in f.values() for i in y.values()
    ]:
        if d not in known:
            out.append(f"profile/index.json: dataset_id {d!r} sem metadados (proveniência)")
    v = validator("profile.schema.json")
    for f in sorted((root / "profile").glob("*.json")):
        if f.name == "index.json":
            continue
        d = json.loads(f.read_text())
        out += _errors(v, d, f"profile/{f.name}")
        for flow in ("x", "m"):
            for y, row in d.get(flow, {}).items():
                missing = [c for c, _ in row.get("c", []) if c not in ds.get(flow, {}).get(y, {})]
                if missing:
                    out.append(
                        f"profile/{f.name}: {flow} {y} capítulos sem dataset: {missing[:5]} (proveniência)"
                    )
    return out
