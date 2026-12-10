"""Monta o banco de trabalho (DuckDB) a partir dos manifestos e publica os JSON do site."""

from __future__ import annotations

import json
import os
import shutil
from datetime import UTC, datetime

import duckdb
import yaml

from . import paths
from .manifest import Manifest
from .registry import load_sources
from .sources.comtrade import normalize as ct_norm
from .sources.comtrade import profile as ct_prof
from .sources.comtrade import publish as ct_pub
from .sources.eia import publish as eia_pub
from .sources.faostat import publish as fao_pub
from .sources.usgs_mcs import publish as usgs_pub
from .sources.wb_pinksheet import publish as wb_pub


def latest_manifests(source_id: str) -> dict[str, Manifest]:
    """slug → manifesto mais recente."""
    out: dict[str, Manifest] = {}
    for f in sorted(paths.MANIFESTS.glob(f"{source_id}__*.json")):
        m = Manifest.read(f)
        slug = m.dataset_id.split(":")[1]
        out[slug] = m  # sorted → o último é o mais recente
    return out


def reg_commodities() -> list[dict]:
    return yaml.safe_load((paths.REGISTRY / "commodities.yaml").read_text())["commodities"]


def build_production(
    con: duckdb.DuckDBPyConnection, reg: list[dict], used: dict[str, Manifest]
) -> list[dict]:
    """Uma série de produção por entrada do registry (commodities[].production[]), qualquer fonte."""
    series = [
        {**p, "commodity": c["id"], "hs": p.get("hs") or [t["hs"] for t in c.get("trade", [])]}
        for c in reg
        for p in c.get("production", [])
    ]
    manifests = {
        "faostat": latest_manifests("faostat").get("qcl"),
        "eia": latest_manifests("eia").get("intl"),
        "usgs-mcs": latest_manifests("usgs-mcs").get("mcs"),
    }
    fao_items = [str(p["faostat"]["item"]) for p in series if "faostat" in p]
    if fao_items and manifests["faostat"]:
        fao_pub.load(con, manifests["faostat"], fao_items)
    usgs_rows = usgs_pub.read_rows(manifests["usgs-mcs"]) if manifests["usgs-mcs"] else []

    out = []
    for p in series:
        source = next(k for k in ("faostat", "eia", "usgs-mcs") if k in p)
        m = manifests[source]
        if not m:
            print(f"  ! sem manifesto de {source}: rode `mercator fetch {source}` ({p['id']})")
            continue
        if source == "faostat":
            data = fao_pub.build_production(con, m, p["commodity"], str(p["faostat"]["item"]), p["id"])
        elif source == "eia":
            data = eia_pub.build_production(m, p["commodity"], p["eia"]["geoset"], p["id"])
        else:
            legacy = legacy_usgs(p["usgs-mcs"]["chapter"]) if "chapter" in p["usgs-mcs"] else []
            data = usgs_pub.build_production(usgs_rows, m, p["commodity"], p["usgs-mcs"], p["id"], legacy)
            for lm, _ in legacy:
                if lm.dataset_id in (data.get("ds") or []):
                    used[lm.dataset_id] = lm
        if not data["years"]:
            print(f"  ! {source} sem dados para {p['id']}")
            continue
        _write(f"production/{p['id']}.json", data)
        used[m.dataset_id] = m
        entry = {
            "id": p["id"],
            "commodity": p["commodity"],
            "hs": p["hs"],
            "source": source,
            "years": data["years"],
            "latest": data["years"][-1],
        }
        if "name" in p:
            entry["name"] = p["name"]
        out.append(entry)
    return out


def legacy_usgs(chapter: str) -> list[tuple[Manifest, list[dict]]]:
    """Edições antigas do MCS para um mineral: o data release próprio ou o arquivo mundial consolidado."""
    from .sources.usgs_mcs.connector import legacy_slug

    out = []
    for slug, m in latest_manifests("usgs-mcs").items():
        ed = m.query.get("edition")
        if ed and slug in (legacy_slug(int(ed), chapter), f"mcs{ed}-world"):
            out.append((m, usgs_pub.read_legacy(m)))
    return out


def trade_products() -> list[dict]:
    return [
        {"commodity": c["id"], "group": c.get("group", "other"), **p}
        for c in reg_commodities()
        for p in c.get("trade", [])
    ]


def citation(m: Manifest) -> str | None:
    """Citação no formato exigido pela fonte, quando ela define um (FAO: Database Terms of Use, §3)."""
    if m.source_id == "eia":
        return f"Source: U.S. Energy Information Administration ({datetime.fromisoformat(m.query['updated']):%b %Y})."
    if m.source_id == "usgs-mcs" and m.query.get("citation"):
        return str(m.query["citation"])
    if m.source_id == "faostat":
        updated = m.query.get("updated", m.retrieved_at)[:4]
        accessed = datetime.fromisoformat(m.retrieved_at).strftime("%d %B %Y")
        name = m.title.removeprefix("FAOSTAT: ")
        return f"FAO. {updated}. FAOSTAT: {name}. Accessed on {accessed}. {m.public_url} Licence: CC-BY-4.0."
    return None


def dataset_entry(m: Manifest) -> dict:
    return {
        "source": m.source_id,
        "title": m.title,
        "retrieved_at": m.retrieved_at,
        "public_url": m.public_url,
        **({"citation": c} if (c := citation(m)) else {}),
    }


def build_profile(con: duckdb.DuckDBPyConnection, ms: dict[str, Manifest]) -> set[str]:
    """Perfil do país por capítulo HS2 (data/profile/). Só anos com todos os capítulos, salvo
    MERCATOR_PARTIAL_PROFILE=1 (pré-visualização local; nunca publicar assim). Devolve as fontes citadas."""
    from .sources.comtrade.connector import chapters
    from .sources.ncm.connector import chapter_names

    out = paths.WEB_DATA / "profile"
    shutil.rmtree(out, ignore_errors=True)
    chs = chapters()
    years = sorted({int(slug.rsplit("-", 1)[1]) for slug in ms if slug.split("-")[0][2:] in chs})
    complete = ct_prof.complete_years(chs, set(ms), years)
    partial = os.environ.get("MERCATOR_PARTIAL_PROFILE") == "1"
    pub_years = years if partial else complete
    ncm = latest_manifests("ncm").get("ncm")
    if not pub_years or not ncm:
        print(f"  · perfil: nenhum ano com os {len(chs)} capítulos completos (ou sem NCM); não publicado")
        return set()
    profiles, labels = ct_prof.build_profiles(con, pub_years)
    pt = chapter_names(ncm)
    en = dict(con.execute("select code, description from hs_codes where length(code) = 2").fetchall())
    ds: dict[str, dict[str, dict[str, str]]] = {"x": {}, "m": {}}
    used = {ncm.dataset_id: ncm}
    for y in pub_years:
        for f in ("x", "m"):
            for c in chs:
                if m := ms.get(f"hs{c}-{f}-{y}"):
                    ds[f].setdefault(str(y), {})[c] = m.dataset_id
                    used[m.dataset_id] = m
    for iso3, prof in profiles.items():
        _write(f"profile/{iso3}.json", {"iso3": iso3, **prof})
    _write(
        "profile/index.json",
        {
            "years": pub_years,
            "partial": partial and pub_years != complete,
            "names_dataset_id": ncm.dataset_id,
            "chapters": {
                c: {"pt": pt.get(c, ""), "en": en.get(c, "").split(" - ", 1)[-1].strip()} for c in chs
            },
            "labels": labels,
            "ds": ds,
            "datasets": {m.dataset_id: dataset_entry(m) for m in used.values()},
        },
    )
    flag = " (PARCIAL: pré-visualização)" if partial and pub_years != complete else ""
    print(f"  ✓ perfil: {len(profiles)} países, anos {pub_years}{flag}")
    return {m.source_id for m in used.values()}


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
                for ds in [f["dataset_id"], *f.get("mirror", {}).get("dataset_ids", [])]:
                    used[ds] = next(m for m in trade if m.dataset_id == ds)
        desc = con.execute("select description from hs_codes where code = ?", [hs]).fetchone()
        products.append(
            {
                "hs": hs,
                "commodity": p["commodity"],
                "group": p.get("group", "other"),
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
    production = build_production(con, reg_commodities(), used)

    index = {
        "generated_at": datetime.now(UTC).isoformat(timespec="seconds"),
        # Ano padrão ÚNICO: trocar de produto não faz o ano "pular".
        "defaultYear": min(p["defaultYear"] for p in products),
        "partialThreshold": ct_pub.PARTIAL,
        "products": products,
        "production": production,
        "commodities": {c["id"]: c["name"] for c in reg_commodities()},
        # séries de preço por commodity (a página de metodologia monta a tabela de cobertura daqui)
        "priceSeries": {
            c["id"]: c.get("prices", {}).get("wb-pinksheet", []) for c in reg_commodities() if c.get("prices")
        },
        "sources": {
            s.id: {
                "name": s.name,
                "publisher": s.publisher,
                "homepage": s.homepage,
                "layer": s.layer,
                "kind": s.kind,
                "terms": s.terms,
            }
            for s in sources.values()
            if s.id in {m.source_id for m in used.values()}
        },
        "datasets": {m.dataset_id: dataset_entry(m) for m in used.values()},
    }
    # fontes citadas só pelo perfil (ex.: NCM) também entram na lista de fontes do site
    for sid in build_profile(con, ms) - set(index["sources"]):
        src = sources[sid]
        index["sources"][sid] = {
            "name": src.name,
            "publisher": src.publisher,
            "homepage": src.homepage,
            "layer": src.layer,
            "kind": src.kind,
            "terms": src.terms,
        }
    _write("index.json", index)
    con.close()
    from .validate import validate_published

    if problems := validate_published():
        raise SystemExit("publicado inválido (schema/ ou proveniência):\n  " + "\n  ".join(problems[:20]))
    return index
