"""Monta o banco de trabalho (DuckDB) a partir dos manifestos e publica os JSON do site."""

from __future__ import annotations

import json
from datetime import UTC, datetime

import duckdb
import yaml

from . import paths
from .manifest import Manifest
from .registry import load_sources
from .sources.comtrade import normalize as ct_norm
from .sources.comtrade import publish as ct_pub
from .sources.wb_pinksheet import publish as wb_pub


def latest_manifests(source_id: str) -> dict[str, Manifest]:
    """slug → manifesto mais recente."""
    out: dict[str, Manifest] = {}
    for f in sorted(paths.MANIFESTS.glob(f"{source_id}__*.json")):
        m = Manifest.read(f)
        slug = m.dataset_id.split(":")[1]
        out[slug] = m  # sorted → o último é o mais recente
    return out


def trade_products() -> list[dict]:
    reg = yaml.safe_load((paths.REGISTRY / "commodities.yaml").read_text())["commodities"]
    return [{"commodity": c["id"], **p} for c in reg for p in c.get("trade", [])]


def _write(rel: str, data: object) -> None:
    out = paths.WEB_DATA / rel
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")))


def build() -> dict:
    paths.DATA.joinpath("work").mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(paths.DATA / "work" / "mercator.duckdb"))
    ms = latest_manifests("comtrade")
    ct_norm.load_areas(con, ms["ref-reporters"], ms["ref-partners"])
    ct_norm.load_hs(con, ms["ref-hs"])
    trade = [m for slug, m in ms.items() if slug.startswith("hs")]
    ct_norm.load_trade(con, trade)

    sources = load_sources()
    used: dict[str, Manifest] = {}
    products = []
    for p in trade_products():
        hs = p["hs"]
        cov = ct_pub.coverage(con, hs)
        if not cov:
            print(f"  ! sem dados para HS {hs}")
            continue
        for year in sorted(cov):
            s = ct_pub.build_slice(con, hs, year)
            _write(f"trade/{hs}/{year}.json", s)
            for f in s["flows"].values():
                used[f["dataset_id"]] = next(m for m in trade if m.dataset_id == f["dataset_id"])
        desc = con.execute("select description from hs_codes where code = ?", [hs]).fetchone()
        products.append(
            {
                "hs": hs,
                "commodity": p["commodity"],
                "name": p["name"],
                "official": desc[0] if desc else None,
                "years": sorted(cov),
                "defaultYear": ct_pub.default_year(cov),
                "coverage": {str(y): n for y, n in sorted(cov.items())},
            }
        )

    # ---- preços (Pink Sheet) ----
    wb = latest_manifests("wb-pinksheet").get("monthly")
    if wb:
        reg = yaml.safe_load((paths.REGISTRY / "commodities.yaml").read_text())["commodities"]
        wanted = {name: c["id"] for c in reg for name in c.get("prices", {}).get("wb-pinksheet", [])}
        prices = wb_pub.build_prices(wb, wanted)
        _write("prices.json", prices)
        used[wb.dataset_id] = wb
    else:
        print("  ! sem manifesto do Pink Sheet: rode `mercator fetch wb-pinksheet`")

    index = {
        "generated_at": datetime.now(UTC).isoformat(timespec="seconds"),
        # Ano padrão ÚNICO: trocar de produto não faz o ano "pular".
        "defaultYear": min(p["defaultYear"] for p in products),
        "partialThreshold": ct_pub.PARTIAL,
        "products": products,
        "sources": {
            s.id: {"name": s.name, "publisher": s.publisher, "homepage": s.homepage}
            for s in sources.values()
            if s.id in {m.source_id for m in used.values()}
        },
        "datasets": {
            m.dataset_id: {
                "source": m.source_id,
                "title": m.title,
                "retrieved_at": m.retrieved_at,
                "public_url": m.public_url,
            }
            for m in used.values()
        },
    }
    _write("index.json", index)
    con.close()
    return index
