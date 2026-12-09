"""Bulk QCL (zip) → produção (formato comum em ../../production.py).

Licença: CC BY 4.0 (Statistical Database Terms of Use da FAO; ADR 0011).
Elementos: 5510 Production (t), 5312 Area harvested (ha), 5412 Yield (kg/ha) — todos publicados pela FAO.
Agregados regionais (Area Code >= 5000) e "China" agregada (351) não vão para o mapa; o total mundial
oficial (5000, "World") é o denominador das participações.
"""

from __future__ import annotations

import zipfile

import duckdb

from ... import paths
from ...manifest import Manifest
from ...production import START, Series, iso3_from_numeric

ELEMENTS = {"5510": "v", "5312": "ha", "5412": "y"}
WORLD = 5000
CHINA_AGGREGATE = 351

m49_to_iso3 = iso3_from_numeric  # nome antigo, usado nos testes


def _csv(manifest: Manifest) -> str:
    """Extrai o CSV normalizado (uma vez por edição) para data/work."""
    zpath = paths.ROOT / manifest.files[0].path
    out_dir = paths.DATA / "work" / "faostat" / manifest.files[0].sha256[:12]
    with zipfile.ZipFile(zpath) as z:
        name = next(n for n in z.namelist() if n.endswith("(Normalized).csv"))
        target = out_dir / name
        if not target.exists():
            z.extract(name, out_dir)
    return str(target)


def load(con: duckdb.DuckDBPyConnection, manifest: Manifest, items: list[str]) -> None:
    csv = _csv(manifest)
    elements = ", ".join(f"'{e}'" for e in ELEMENTS)
    wanted = ", ".join(f"'{i}'" for i in items)
    con.execute("drop table if exists fao_qcl")
    con.execute(
        f"""
        create table fao_qcl as
        select cast("Area Code" as int) as area, replace("Area Code (M49)", '''', '') as m49, "Area" as name,
               "Item Code" as item, "Item" as item_name, "Element Code" as element,
               cast(Year as int) as year, try_cast(Value as double) as value, Flag as flag
        from read_csv('{csv}', all_varchar=true)
        where "Item Code" in ({wanted}) and "Element Code" in ({elements})
          and cast(Year as int) >= {START}
        """
    )


def build_production(
    con: duckdb.DuckDBPyConnection,
    manifest: Manifest,
    commodity: str,
    item: str,
    series_id: str | None = None,
) -> dict:
    rows = con.execute(
        """select area, m49, name, element, year, value, flag, item_name from fao_qcl
           where item = ? and value is not null order by year""",
        [item],
    ).fetchall()
    years = sorted({r[4] for r in rows if r[0] == WORLD and r[3] == "5510"})
    s = Series(
        id=series_id or commodity,
        commodity=commodity,
        source="faostat",
        dataset_id=manifest.dataset_id,
        code=f"FAO {item}",
        name=rows[0][7] if rows else "",
        unit="t",
        years=years,
    )
    skipped: set[str] = set()
    for area, m49, name, element, year, value, flag, _ in rows:
        key = ELEMENTS[element]
        if area == WORLD:
            if key == "v":
                s.world[year] = value
            continue
        if area >= 5000 or area == CHINA_AGGREGATE:
            continue
        iso3 = iso3_from_numeric(m49)
        if not iso3:
            skipped.add(name)
            continue
        s.extra[iso3] = {"ac": area}
        s.put(iso3, year, value, key, flag or "")
    if skipped:
        print(f"  · {commodity}: entidades sem ISO3 atual ignoradas: {', '.join(sorted(skipped))}")
    return s.to_json()
