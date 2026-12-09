"""MCS<ano>_Commodities_Data.csv → produção (formato comum).

CC0 (data release do USGS; ADR 0012). Cada edição traz só os 2 anos mais recentes, e o último é estimado.
Só os principais produtores aparecem por nome; o resto vem como "Other countries" (vai em `others`).
O total mundial vem só arredondado (é o número impresso no MCS).
Países vêm por NOME: o mapeamento para ISO3 está em NAMES (+ pycountry). Nome desconhecido = erro.
"""

from __future__ import annotations

import csv
import io
import re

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


def clean_name(name: str) -> str:
    """'United\xa0States (includes Puerto Rico)' → 'United States'; ’ → '; 'New Caledonia9' → sem a nota."""
    name = name.replace("\xa0", " ").replace("’", "'").strip()
    name = re.sub(r"\s*\(.*\)$", "", name).strip()
    return re.sub(r"(?<=[a-z])\d+$", "", name)  # chamada de nota de rodapé colada ao nome


def name_to_iso3(name: str) -> str:
    # NAMES antes da limpeza: "Congo (Kinshasa)" ≠ "Congo" (os parênteses aqui fazem parte do nome)
    raw = name.replace("\xa0", " ").replace("’", "'").strip()
    if raw in NAMES:
        return NAMES[raw]
    name = clean_name(raw)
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


Year = dict  # {"world": v, "others": v, "countries": {iso3: (v, flag)}}


def _current_years(rows: list[dict], src: dict) -> tuple[str, dict[int, Year]]:
    """Edição atual (MCS2026+, formato longo)."""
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
    out: dict[int, Year] = {}
    for r in sel:
        if not r["Year"].isdigit():
            continue
        y, v = int(r["Year"]), _num(r["Value"])
        if v is None:
            continue
        flag = "E" if r["Notes"].startswith("Estimated") else ""
        _put(out, y, r["Country"], v * k, flag)
    return unit, out


def _put(out: dict[int, Year], y: int, country: str, v: float, flag: str) -> None:
    year = out.setdefault(y, {"countries": {}})
    c = clean_name(country).lower()
    if c.startswith(WORLD.lower()):
        year["world"] = v
    elif c == OTHERS.lower():
        year["others"] = v
    else:
        iso3 = name_to_iso3(country)
        prev = year["countries"].get(iso3)
        year["countries"][iso3] = ((prev[0] if prev else 0) + v, flag)  # ex.: duas linhas do mesmo país


# formato largo das edições 2022–2025: Prod_kt_2021, Prod_kt_est_2022, PROD_2023, "PROD_EST_ 2024"…
PROD_COL = re.compile(r"^prod_(?:(kt|t)_)?(est_?)?(\d{4})$", re.IGNORECASE)
COL_SCALE = {"kt": 1000.0, "t": 1.0}


def read_legacy(manifest: Manifest) -> list[dict]:
    raw = (paths.ROOT / manifest.files[0].path).read_bytes()
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("cp1252", errors="replace")
    rows = list(csv.DictReader(io.StringIO(text)))
    return [{(k or "").strip(): (v or "").strip() for k, v in r.items()} for r in rows]


def _legacy_years(rows: list[dict], src: dict) -> dict[int, Year]:
    """Uma edição antiga: filtra o mineral (coluna COMMODITY, se existir) e o Type pelo trecho `legacy_type`."""
    chapter = src["chapter"].upper()
    want = src["legacy_type"].lower()
    out: dict[int, Year] = {}
    for r in rows:
        com = r.get("COMMODITY") or r.get("Commodity")
        if com is not None and com.upper() != chapter:
            continue
        if want not in (r.get("TYPE") or r.get("Type") or "").lower():
            continue
        country = r.get("COUNTRY") or r.get("Country") or ""
        for col, val in r.items():
            m = PROD_COL.match(col.replace(" ", ""))
            if not m:
                continue
            k = COL_SCALE.get((m.group(1) or "").lower()) or UNITS.get(r.get("UNIT_MEAS", ""), ("t", 1.0))[1]
            v = _num(val)
            if v is None:
                continue
            _put(out, int(m.group(3)), country, v * k, "E" if m.group(2) else "")
    return out


def _code(current: Manifest, legacy: list[Manifest]) -> str:
    eds = sorted({int(m.query.get("edition", 0)) for m in [current, *legacy]})
    return f"USGS MCS{eds[0]}" if len(eds) == 1 else f"USGS MCS{eds[0]}–{eds[-1]}"


def build_production(
    rows: list[dict],
    manifest: Manifest,
    commodity: str,
    src: dict,
    series_id: str,
    legacy: list[tuple[Manifest, list[dict]]] = (),
) -> dict:
    """Junta a edição atual com as antigas: cada ano vem da edição MAIS RECENTE que o traz
    (o 1º ano de cada edição é revisado; o 2º, estimado)."""
    unit, years = _current_years(rows, src)
    origin = {y: manifest.dataset_id for y in years}
    for lm, lrows in sorted(legacy, key=lambda t: -int(t[0].query.get("edition", 0))):
        for y, data in _legacy_years(lrows, src).items():
            if y not in years and y >= START and data["countries"]:
                years[y] = data
                origin[y] = lm.dataset_id
    ys = sorted(y for y in years if y >= START)
    s = Series(
        id=series_id,
        commodity=commodity,
        source="usgs-mcs",
        dataset_id=manifest.dataset_id,
        code=_code(manifest, [m for m, _ in legacy if m.dataset_id in origin.values()]),
        name=f"{src['commodity']}: {src['detail']}",
        unit=unit,
        years=ys,
    )
    for y in ys:
        d = years[y]
        if "world" in d:
            s.world[y] = d["world"]
        if "others" in d:
            s.others[y] = d["others"]
        for iso3, (v, flag) in d["countries"].items():
            s.put(iso3, y, v, "v", flag)
    if len(set(origin.values())) > 1:
        s.year_datasets = {y: origin[y] for y in ys}
    return s.to_json()
