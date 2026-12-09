"""Planilha mensal → prices.json (séries das commodities do registry).

Licença: CC BY 4.0 (ADR 0010) — publicar as séries é permitido com atribuição.
"""

from __future__ import annotations

import re

import openpyxl

from ... import paths
from ...manifest import Manifest

SHEET = "Monthly Prices"
NAME_ROW, UNIT_ROW, FIRST_DATA_ROW = 5, 6, 7
START = "2010-01"  # quebras de série antigas (ex.: minério de ferro contrato → spot em 2008)
PERIOD = re.compile(r"^(\d{4})M(\d{2})$")
UNIT = re.compile(r"^\(\$/([\w ]+)\)$")  # ($/kg), ($/mt), ($/troy oz), ($/mmbtu)


# Na aba Description o texto nem sempre começa com o nome da coluna.
DESC_PREFIX = {
    "Crude oil, Brent": "Crude oil, UK Brent",
    "Crude oil, WTI": "Crude oil, US, West Texas",
    "Iron ore, cfr spot": "Iron ore (any origin)",
    "Copper": "Copper (LME)",
}


def _descriptions(wb) -> list[str]:
    """Todos os textos da aba Description (a 1ª coluna de texto de cada linha)."""
    out = []
    for row in wb["Description"].iter_rows(values_only=True):
        cells = [str(c).strip() for c in row if c is not None and str(c).strip() not in ("", "*")]
        if cells:
            out.append(cells[0])
    return out


def build_prices(manifest: Manifest, wanted: dict[str, str]) -> dict:
    """wanted: nome exato da coluna → commodity_id."""
    wb = openpyxl.load_workbook(paths.ROOT / manifest.files[0].path, read_only=True, data_only=True)
    ws = wb[SHEET]
    rows = ws.iter_rows(values_only=True)
    header = []
    for i, row in enumerate(rows, start=1):
        if i == 1:
            title = row[0]
        if i == 4:
            updated = str(row[0]).replace("Updated on ", "")
        if i == NAME_ROW:
            header = [str(x).strip() if x is not None else None for x in row]  # "Rice, Thai 5% " tem espaço
        if i == UNIT_ROW:
            units = list(row)
            break
    cols = {name: j for j, name in enumerate(header) if name in wanted}
    missing = set(wanted) - set(cols)
    if missing:
        raise RuntimeError(f"séries não encontradas na planilha: {sorted(missing)}")

    points: dict[str, list] = {name: [] for name in cols}
    for row in rows:
        m = PERIOD.match(str(row[0] or ""))
        if not m:
            continue
        ym = f"{m.group(1)}-{m.group(2)}"
        if ym < START:
            continue
        for name, j in cols.items():
            v = row[j]
            if isinstance(v, (int, float)):
                points[name].append([ym, round(float(v), 4)])

    descriptions = _descriptions(wb)
    series = []
    for name, j in cols.items():
        unit = UNIT.match(str(units[j]).strip())
        prefix = DESC_PREFIX.get(name, name)
        desc = next((d for d in descriptions if d.startswith(prefix)), None)
        series.append(
            {
                "id": re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-"),
                "name": name,
                "commodity": wanted[name],
                "unit": unit.group(1).replace(" ", "_") if unit else str(units[j]),  # troy oz → troy_oz
                "description": desc,
                "points": points[name],
            }
        )
    return {
        "dataset_id": manifest.dataset_id,
        "title": title,
        "updated": updated,
        "series": series,
    }
