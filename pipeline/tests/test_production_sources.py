import json
import zipfile

import pytest

from mercator_pipeline import paths
from mercator_pipeline.manifest import Manifest, RawFile
from mercator_pipeline.sources.eia import publish as eia
from mercator_pipeline.sources.usgs_mcs import publish as usgs


def _m(source: str, path: str, **query) -> Manifest:
    return Manifest(
        dataset_id=f"{source}:x:2026-12-09",
        source_id=source,
        title="t",
        public_url="https://example.org",
        retrieved_at="2026-12-09T00:00:00+00:00",
        query=query,
        files=[RawFile(path, "0", 0)],
    )


def _row(country, detail, year, value, notes=""):
    return {
        "Commodity": "Copper",
        "Country": country,
        "Statistics_detail": detail,
        "Unit": "thousand metric tons",
        "Year": year,
        "Value": value,
        "Notes": notes,
    }


def test_usgs_names_world_others_and_estimates():
    rows = [
        _row("Chile", "Mine production", "2024", "5,510"),
        _row("Chile", "Mine production", "2025", "5,300", "Estimated."),
        _row("Congo (Kinshasa)", "Mine production", "2025", "3,200", "Estimated."),
        _row("Chile", "Mine production: rounded", "2025", "5,300"),  # duplicata arredondada: ignorada
        _row("World total", "Mine production: rounded", "2025", "23,000", "Estimated."),
        _row("Other countries", "Mine production", "2025", "3,000", "Estimated."),
        _row("Peru", "Mine production", "2025", "W"),  # sigiloso: sem valor
    ]
    d = usgs.build_production(
        rows,
        _m("usgs-mcs", "x", edition=2026),
        "copper",
        {"commodity": "Copper", "detail": "Mine production"},
        "copper-mine",
    )
    assert d["years"] == [2024, 2025]
    assert d["countries"]["CHL"] == {"v": [5510000, 5300000], "f": "-E"}
    assert set(d["countries"]) == {"CHL", "COD"}
    assert d["world"] == [None, 23000000] and d["others"] == [None, 3000000]
    assert d["item"]["code"] == "USGS MCS2026"


def test_usgs_unknown_country_fails_loudly():
    with pytest.raises(KeyError):
        usgs.name_to_iso3("Atlantis")


def test_eia_reads_geoset_converts_units_and_skips_aggregates(tmp_path, monkeypatch):
    monkeypatch.setattr(paths, "ROOT", tmp_path)
    lines = [
        {"geoset_id": "G.A", "name": "Crude oil production, Annual", "units": "thousand barrels per day"},
        {
            "series_id": "s1",
            "geoset_id": "G.A",
            "geography": "WLD",
            "name": "Crude oil production, World, Annual",
            "units": "thousand barrels per day",
            "data": [["2024", 100.0], ["1999", 90.0]],
        },
        {
            "series_id": "s2",
            "geoset_id": "G.A",
            "geography": "BRA",
            "name": "Crude oil production, Brazil, Annual",
            "units": "thousand barrels per day",
            "data": [["2024", 3.5], ["2023", "NA"]],
        },
        {
            "series_id": "s3",
            "geoset_id": "G.A",
            "geography": "ARE+BHR+KWT",
            "name": "x",
            "units": "thousand barrels per day",
            "data": [["2024", 9.0]],
        },
        {"series_id": "s4", "geoset_id": "OTHER", "geography": "USA", "units": "x", "data": [["2024", 1.0]]},
    ]
    with zipfile.ZipFile(tmp_path / "intl.zip", "w") as z:
        z.writestr("INTL.txt", "\n".join(json.dumps(x) for x in lines))
    d = eia.build_production(_m("eia", "intl.zip"), "crude-oil", "G.A", "crude-oil")
    assert d["years"] == [2024] and d["unit"] == "bbl/d"
    assert d["world"] == [100000]
    assert d["countries"] == {"BRA": {"v": [3500], "f": "-"}}
