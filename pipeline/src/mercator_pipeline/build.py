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
from .sources.faostat import publish as fao_pub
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


def citation(m: Manifest) -> str | None:
    """Citação no formato exigido pela fonte, quando ela define um (FAO: Database Terms of Use, §3)."""
    if m.source_id == "faostat":
        updated = m.query.get("updated", m.retrieved_at)[:4]
        accessed = datetime.fromisoformat(m.retrieved_at).strftime("%d %B %Y")
        name = m.title.removeprefix("FAOSTAT: ")
        return f"FAO. {updated}. FAOSTAT: {name}. Accessed on {accessed}. {m.public_url} Licence: CC-BY-4.0."
    return None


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

    # ---- produção (FAOSTAT) ----
    production = []
    fao = latest_manifests("faostat").get("qcl")
    reg = yaml.safe_load((paths.REGISTRY / "commodities.yaml").read_text())["commodities"]
    items = {
        c["id"]: str(c["production"]["faostat"]["item"]) for c in reg if "faostat" in c.get("production", {})
    }
    if fao and items:
        fao_pub.load(con, fao, list(items.values()))
        for commodity, item in items.items():
            p = fao_pub.build_production(con, fao, commodity, item)
            if not p["years"]:
                print(f"  ! FAOSTAT sem dados para {commodity} (item {item})")
                continue
            _write(f"production/{commodity}.json", p)
            production.append(
                {"commodity": commodity, "source": "faostat", "years": p["years"], "latest": p["years"][-1]}
            )
        used[fao.dataset_id] = fao
    elif items:
        print("  ! sem manifesto do FAOSTAT: rode `mercator fetch faostat`")

    index = {
        "generated_at": datetime.now(UTC).isoformat(timespec="seconds"),
        # Ano padrão ÚNICO: trocar de produto não faz o ano "pular".
        "defaultYear": min(p["defaultYear"] for p in products),
        "partialThreshold": ct_pub.PARTIAL,
        "products": products,
        "production": production,
        "commodities": {c["id"]: c["name"] for c in reg},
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
                **({"citation": c} if (c := citation(m)) else {}),
            }
            for m in used.values()
        },
    }
    _write("index.json", index)
    con.close()
    return index
