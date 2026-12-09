"""Download em lote do FAOSTAT (domínio QCL: produção agrícola e pecuária).

O arquivo "All Data (Normalized)" é a fonte primária publicada pela FAO, sem chave de API.
A data de atualização vem do catálogo oficial (datasets_E.json); se a edição não mudou, nada é baixado.
"""

from __future__ import annotations

import httpx

from ... import paths
from ...manifest import Manifest, store_raw

SOURCE_ID = "faostat"
CATALOG = "https://bulks-faostat.fao.org/production/datasets_E.json"
DOMAIN = "QCL"
PUBLIC_URL = "https://www.fao.org/faostat/en/#data/QCL"


def catalog_entry(client: httpx.Client, code: str = DOMAIN) -> dict:
    data = client.get(CATALOG, timeout=60).json()["Datasets"]["Dataset"]
    for d in data:
        if d["DatasetCode"] == code:
            return d
    raise RuntimeError(f"domínio {code} não encontrado em {CATALOG}")


def fetch_qcl(client: httpx.Client, refresh: bool = False) -> Manifest:
    entry = catalog_entry(client)
    updated = entry["DateUpdate"][:10]
    found = sorted(paths.MANIFESTS.glob(f"{SOURCE_ID}__qcl__*.json"))
    if found and not refresh:
        last = Manifest.read(found[-1])
        if last.query.get("updated") == updated:
            return last  # mesma edição já baixada
    url = entry["FileLocation"]
    r = client.get(url, timeout=600, follow_redirects=True)
    r.raise_for_status()
    return store_raw(
        source_id=SOURCE_ID,
        slug="qcl",
        title=f"FAOSTAT: {entry['DatasetName']}",
        public_url=PUBLIC_URL,
        query={"domain": DOMAIN, "file": url, "updated": updated, "catalog": CATALOG},
        content=r.content,
        extension="zip",
    )
