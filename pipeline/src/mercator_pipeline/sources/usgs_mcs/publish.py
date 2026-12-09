"""MCS<ano>_Commodities_Data.csv → produção (formato comum).

CC0 (data release do USGS; ADR 0012). Cada edição traz só os 2 anos mais recentes, e o último é estimado.
Só os principais produtores aparecem por nome; o resto vem como "Other countries" (vai em `others`).
O total mundial vem só arredondado (é o número impresso no MCS).
Países vêm por NOME: o mapeamento para ISO3 está em NAMES (+ pycountry). Nome desconhecido = erro.
"""

from __future__ import annotations

import csv
import io

import pycountry

from ... import paths
from ...manifest import Manifest
from ...production import START, Series

WORLD = "World total"
OTHERS = "Other countries"
UNITS = {"thousand metric tons": ("t", 1000.0), "metric tons": ("t", 1.0)}
# Nomes do USGS que o pycountry não resolve direto.
NAMES = {
    "Congo (Kinshasa)": "COD",
    "Congo (Brazzaville)": "COG",
    "Korea, Republic of": "KOR",
    "Korea, North": "PRK",
    "Russia": "RUS",
    "Iran": "IRN",
    "Turkey": "TUR",
    "Burma": "MMR",
    "Laos": "LAO",
    "Vietnam": "VNM",
    "Bolivia": "BOL",
    "Venezuela": "VEN",
    "Tanzania": "TZA",
    "Syria": "SYR",
    "Taiwan": "TWN",
}


def name_to_iso3(name: str) -> str:
    if name in NAMES:
        return NAMES[name]
    c = pycountry.countries.get(name=name) or pycountry.countries.get(common_name=name)
    if not c:
        raise KeyError(f"USGS: país sem ISO3 conhecido: {name!r} (adicione em NAMES)")
    return c.alpha_3


def _num(v: str) -> float | None:
    try:
        return float(v.replace(",", ""))
    except ValueError:
        return None  # "W" (sigiloso), "—", "NA"…


def read_rows(manifest: Manifest) -> list[dict]:
    raw = (paths.ROOT / manifest.files[0].path).read_bytes()
    return list(csv.DictReader(io.StringIO(raw.decode("cp1252"))))


def build_production(rows: list[dict], manifest: Manifest, commodity: str, src: dict, series_id: str) -> dict:
    # o total mundial só existe na variante arredondada ("…, rounded" / "…: rounded"), como na publicação
    details = {src["detail"], f"{src['detail']}, rounded", f"{src['detail']}: rounded"}
    sel = [
        r
        for r in rows
        if r["Commodity"] == src["commodity"]
        and r["Statistics_detail"] in details
        and (r["Statistics_detail"] == src["detail"]) != (r["Country"] == WORLD)
    ]
    if not sel:
        raise RuntimeError(f"USGS: nada para {src}")
    unit, k = UNITS[sel[0]["Unit"]]
    years = sorted({int(r["Year"]) for r in sel if r["Year"].isdigit() and int(r["Year"]) >= START})
    s = Series(
        id=series_id,
        commodity=commodity,
        source="usgs-mcs",
        dataset_id=manifest.dataset_id,
        code=f"USGS MCS{manifest.query.get('edition', '')}",
        name=f"{src['commodity']}: {src['detail']}",
        unit=unit,
        years=years,
    )
    for r in sel:
        if not r["Year"].isdigit():
            continue
        y, v = int(r["Year"]), _num(r["Value"])
        if v is None:
            continue
        flag = "E" if r["Notes"].startswith("Estimated") else ""
        if r["Country"] == WORLD:
            s.world[y] = v * k
        elif r["Country"] == OTHERS:
            s.others[y] = v * k
        else:
            s.put(name_to_iso3(r["Country"]), y, v * k, "v", flag)
    return s.to_json()
