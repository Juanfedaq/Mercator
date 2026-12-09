"""Download em lote da EIA: International Energy Data (INTL.zip), sem chave de API.

A edição é a data `last_updated` do manifesto oficial dos bulks; se não mudou, nada é baixado.
"""

from __future__ import annotations

import httpx

from ... import paths
from ...manifest import Manifest, store_raw

SOURCE_ID = "eia"
MANIFEST_URL = "https://www.eia.gov/opendata/bulk/manifest.txt"
PUBLIC_URL = "https://www.eia.gov/international/data/world"


def bulk_entry(client: httpx.Client, dataset: str = "INTL") -> dict:
    return client.get(MANIFEST_URL, timeout=60, follow_redirects=True).json()["dataset"][dataset]


def fetch_intl(client: httpx.Client, refresh: bool = False) -> Manifest:
    entry = bulk_entry(client)
    updated = entry["last_updated"]
    found = sorted(paths.MANIFESTS.glob(f"{SOURCE_ID}__intl__*.json"))
    if found and not refresh:
        last = Manifest.read(found[-1])
        if last.query.get("updated") == updated:
            return last
    url = entry["accessURL"]
    r = client.get(url, timeout=600, follow_redirects=True)
    r.raise_for_status()
    return store_raw(
        source_id=SOURCE_ID,
        slug="intl",
        title=f"EIA: {entry['title']}",
        public_url=PUBLIC_URL,
        query={"dataset": "INTL", "file": url, "updated": updated, "manifest": MANIFEST_URL},
        content=r.content,
        extension="zip",
    )
