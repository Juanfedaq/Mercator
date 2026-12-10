"""Manifestos de proveniência — ADR 0003.

Cada extração grava o bruto intacto em data/raw/ e um manifesto JSON em data/manifests/.
Todo registro publicado carrega o dataset_id, que aponta para esse manifesto.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import re
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from . import paths

# Parâmetros de URL que nunca podem ser gravados (chaves de API).
SECRET_PARAMS = re.compile(r"(key|token|secret|password|subscription)", re.IGNORECASE)
SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def scrub_url(url: str) -> str:
    """Remove parâmetros com cara de segredo de uma URL."""
    parts = urlsplit(url)
    query = [(k, v) for k, v in parse_qsl(parts.query) if not SECRET_PARAMS.search(k)]
    return urlunsplit(parts._replace(query=urlencode(query)))


def make_dataset_id(source_id: str, slug: str, retrieved: datetime) -> str:
    if not SLUG.match(source_id) or not SLUG.match(slug):
        raise ValueError(f"source_id e slug devem ser kebab-case: {source_id!r}, {slug!r}")
    return f"{source_id}:{slug}:{retrieved.date().isoformat()}"


@dataclass
class RawFile:
    path: str  # relativo à raiz do repo
    sha256: str
    bytes: int


@dataclass
class Manifest:
    dataset_id: str
    source_id: str
    title: str
    public_url: str  # link que um humano abre para conferir o dado (sem chave)
    retrieved_at: str
    query: dict = field(default_factory=dict)
    files: list[RawFile] = field(default_factory=list)

    @property
    def filename(self) -> str:
        return self.dataset_id.replace(":", "__") + ".json"

    def write(self, directory: Path = paths.MANIFESTS) -> Path:
        directory.mkdir(parents=True, exist_ok=True)
        out = directory / self.filename
        out.write_text(json.dumps(asdict(self), indent=2, ensure_ascii=False) + "\n")
        return out

    @classmethod
    def read(cls, path: Path) -> Manifest:
        data = json.loads(path.read_text())
        data["files"] = [RawFile(**f) for f in data.get("files", [])]
        return cls(**data)


def store_raw(
    *,
    source_id: str,
    slug: str,
    title: str,
    public_url: str,
    query: dict,
    content: bytes,
    extension: str,
    retrieved: datetime | None = None,
    compress: bool = False,
    raw_dir: Path = paths.RAW,
    manifest_dir: Path = paths.MANIFESTS,
) -> Manifest:
    """Grava um bruto e seu manifesto. Use isto em todo `fetch` de conector."""
    retrieved = retrieved or datetime.now(UTC)
    dataset_id = make_dataset_id(source_id, slug, retrieved)
    # compress: grava .gz (o DuckDB lê direto). sha256/bytes do manifesto = do arquivo gravado.
    if compress:
        content = gzip.compress(content, mtime=0)
        extension += ".gz"
    target = raw_dir / source_id / f"{slug}__{retrieved.date().isoformat()}.{extension}"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(content)
    try:
        rel = str(target.relative_to(paths.ROOT))
    except ValueError:
        rel = str(target)
    manifest = Manifest(
        dataset_id=dataset_id,
        source_id=source_id,
        title=title,
        public_url=scrub_url(public_url),
        retrieved_at=retrieved.isoformat(timespec="seconds"),
        query={k: v for k, v in query.items() if not SECRET_PARAMS.search(k)},
        files=[RawFile(rel, hashlib.sha256(content).hexdigest(), len(content))],
    )
    manifest.write(manifest_dir)
    return manifest
