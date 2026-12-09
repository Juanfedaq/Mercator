"""INTL.txt (uma série JSON por linha) → produção (formato comum).

Domínio público (EIA Copyrights and Reuse; ADR 0012). Série anual em milhares de barris/dia,
convertida para a unidade base (barris/dia, m³, t). `geography` já vem em ISO3; agregados (WLD, regiões, OPEP…) não são ISO3.
"""

from __future__ import annotations

import json
import zipfile

from ... import paths
from ...manifest import Manifest
from ...production import START, Series, is_iso3

WORLD = "WLD"
SCALE = {
    "thousand barrels per day": ("bbl/d", 1000.0),
    "billion cubic meters": ("m3", 1e9),
    "1000 metric tons": ("t", 1000.0),
}


def build_production(manifest: Manifest, commodity: str, geoset: str, series_id: str) -> dict:
    zpath = paths.ROOT / manifest.files[0].path
    rows = []
    with zipfile.ZipFile(zpath) as z, z.open("INTL.txt") as f:
        for line in f:
            if geoset.encode() not in line:  # filtro barato antes do parse
                continue
            d = json.loads(line)
            if d.get("geoset_id") == geoset and "series_id" in d:  # 1ª linha do geoset é só cabeçalho
                rows.append(d)
    if not rows:
        raise RuntimeError(f"EIA: geoset {geoset} não encontrado no INTL.zip")
    unit, k = SCALE[rows[0]["units"]]
    name = rows[0]["name"].split(",")[0]
    pts = {d["geography"]: {int(y): v for y, v in d["data"] if isinstance(v, int | float)} for d in rows}
    years = sorted(y for y in pts.get(WORLD, {}) if y >= START)
    s = Series(
        id=series_id,
        commodity=commodity,
        source="eia",
        dataset_id=manifest.dataset_id,
        code=f"EIA {geoset.removeprefix('INTL.').removesuffix('.A')}",
        name=name,  # a unidade (convertida) aparece no site
        unit=unit,
        years=years,
    )
    for y in years:
        s.world[y] = pts[WORLD][y] * k
    for geo, data in pts.items():
        if geo == WORLD or not is_iso3(geo):
            continue
        for y, v in data.items():
            s.put(geo, y, v * k)
    return s.to_json()
