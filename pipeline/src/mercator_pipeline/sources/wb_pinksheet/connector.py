"""Download da planilha mensal do Pink Sheet (World Bank Commodity Price Data).

A URL do arquivo muda a cada edição, então ela é descoberta na página oficial. Se a página
mudar de formato, use --url com o link copiado dela.
"""

from __future__ import annotations

import re

import httpx

from ... import paths
from ...manifest import Manifest, store_raw

SOURCE_ID = "wb-pinksheet"
PAGE = "https://www.worldbank.org/en/research/commodity-markets"
LINK = re.compile(r'https://thedocs\.worldbank\.org/[^"\s]+CMO-Historical-Data-Monthly\.xlsx')


def discover_url(client: httpx.Client) -> str:
    html = client.get(PAGE, timeout=60, follow_redirects=True).text
    m = LINK.search(html)
    if not m:
        raise RuntimeError(f"link da planilha mensal não encontrado em {PAGE}; use --url")
    return m.group(0)


def fetch_monthly(client: httpx.Client, url: str | None = None, refresh: bool = False) -> Manifest:
    url = url or discover_url(client)
    edition = url.split("/doc/")[1].split("/")[0] if "/doc/" in url else "unknown"
    found = sorted(paths.MANIFESTS.glob(f"{SOURCE_ID}__monthly__*.json"))
    if found and not refresh:
        last = Manifest.read(found[-1])
        if last.query.get("url") == url:
            return last  # mesma edição já baixada
    r = client.get(url, timeout=120, follow_redirects=True)
    r.raise_for_status()
    return store_raw(
        source_id=SOURCE_ID,
        slug="monthly",
        title="World Bank Commodity Price Data (The Pink Sheet), monthly prices",
        public_url=url,
        query={"url": url, "page": PAGE, "edition": edition},
        content=r.content,
        extension="xlsx",
    )
