"""USGS Mineral Commodity Summaries: data release anual no ScienceBase (CSV), sem chave.

Cada edição (MCS<ano>) é um item do ScienceBase; o conector procura a mais recente publicada e baixa
o arquivo MCS<ano>_Commodities_Data.csv. Se a edição já foi baixada, nada é feito.
"""

from __future__ import annotations

import re
from datetime import UTC, datetime

import httpx

from ... import paths
from ...manifest import Manifest, store_raw

SOURCE_ID = "usgs-mcs"
SEARCH = "https://www.sciencebase.gov/catalog/items"
ITEM = "https://www.sciencebase.gov/catalog/item/{id}"
DOI = re.compile(r"https://doi\.org/10\.5066/\S+?(?=\.?$|\.\s)")


def find_edition(client: httpx.Client) -> tuple[int, dict]:
    """Item do data release da edição mais recente (tenta o ano atual e os dois anteriores)."""
    for year in range(datetime.now(UTC).year, datetime.now(UTC).year - 3, -1):
        title = f"Mineral Commodity Summaries {year} Data Release"
        r = client.get(SEARCH, params={"q": f'"{title}"', "format": "json", "max": 20}, timeout=60)
        for it in r.json().get("items", []):
            if it["title"] == title:
                item = client.get(ITEM.format(id=it["id"]), params={"format": "json"}, timeout=60).json()
                return year, item
    raise RuntimeError("nenhum data release do MCS encontrado no ScienceBase")


def fetch_mcs(client: httpx.Client, refresh: bool = False) -> Manifest:
    year, item = find_edition(client)
    fname = f"MCS{year}_Commodities_Data.csv"
    f = next((f for f in item.get("files", []) if f["name"] == fname), None)
    if not f:
        raise RuntimeError(f"{fname} não está no item {item['id']}")
    found = sorted(paths.MANIFESTS.glob(f"{SOURCE_ID}__mcs__*.json"))
    if found and not refresh:
        last = Manifest.read(found[-1])
        if last.query.get("edition") == year and last.query.get("file_url") == f["url"]:
            return last
    r = client.get(f["url"], timeout=300, follow_redirects=True)
    r.raise_for_status()
    m = DOI.search(item.get("citation", ""))
    doi = m.group(0) if m else ITEM.format(id=item["id"])
    return store_raw(
        source_id=SOURCE_ID,
        slug="mcs",
        title=f"USGS Mineral Commodity Summaries {year} Data Release",
        public_url=doi,
        query={
            "edition": year,
            "item": item["id"],
            "file": fname,
            "file_url": f["url"],
            "citation": item.get("citation"),
            "rights": item.get("rights"),
        },
        content=r.content,
        extension="csv",
    )


# ---- edições anteriores (2022–2025): um data release por mineral, arquivo *_world.csv em formato largo ----
FIRST_LEGACY = 2022  # MCS2020/2021 não têm data release por mineral no ScienceBase


def legacy_slug(edition: int, chapter: str) -> str:
    return f"mcs{edition}-{re.sub(r'[^a-z0-9]+', '-', chapter.lower()).strip('-')}"


def _find_item(client: httpx.Client, query: str, title: str) -> dict | None:
    # busca sem aspas (a frase exata falha em algumas edições) e filtra pelo título exato
    r = client.get(SEARCH, params={"q": query, "format": "json", "max": 20}, timeout=60)
    items = [it for it in r.json().get("items", []) if it["title"].upper() == title.upper()]
    if not items:
        return None
    return client.get(ITEM.format(id=items[0]["id"]), params={"format": "json"}, timeout=60).json()


def _store_legacy(
    client: httpx.Client, slug: str, item: dict, f: dict, edition: int, chapter: str
) -> Manifest:
    content = client.get(f["url"], timeout=120, follow_redirects=True)
    content.raise_for_status()
    m = DOI.search(item.get("citation", ""))
    return store_raw(
        source_id=SOURCE_ID,
        slug=slug,
        title=item["title"],
        public_url=m.group(0) if m else ITEM.format(id=item["id"]),
        query={
            "edition": edition,
            "chapter": chapter,
            "item": item["id"],
            "file": f["name"],
            "file_url": f["url"],
            "citation": item.get("citation"),
        },
        content=content.content,
        extension="csv",
    )


def fetch_legacy(client: httpx.Client, edition: int, chapter: str) -> Manifest | None:
    """Produção mundial de um mineral numa edição antiga. Edições antigas não mudam: baixa uma vez só.

    MCS2022–2024: um data release por mineral com `*_world.csv`. MCS2025: um arquivo mundial consolidado
    (slug `mcs2025-world`), compartilhado por todos os minerais.
    """
    slug = legacy_slug(edition, chapter)
    world_slug = f"mcs{edition}-world"
    for sl in (slug, world_slug):
        if found := sorted(paths.MANIFESTS.glob(f"{SOURCE_ID}__{sl}__*.json")):
            return Manifest.read(found[-1])
    title = f"Mineral Commodity Summaries {edition} - {chapter} Data Release"
    item = _find_item(client, f"Mineral Commodity Summaries {edition} {chapter}", title)
    f = next((f for f in (item or {}).get("files", []) if f["name"].lower().endswith("_world.csv")), None)
    if item and f:
        return _store_legacy(client, slug, item, f, edition, chapter)
    title = f"Mineral Commodity Summaries {edition} - World Production, Capacity, and Reserves Commodity Data Release"
    item = _find_item(client, f"Mineral Commodity Summaries {edition} World", title)
    f = next((f for f in (item or {}).get("files", []) if f["name"].lower().endswith(".csv")), None)
    if item and f:
        return _store_legacy(client, world_slug, item, f, edition, "WORLD")
    return None
