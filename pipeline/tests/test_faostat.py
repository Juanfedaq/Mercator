import duckdb

from mercator_pipeline.build import citation
from mercator_pipeline.manifest import Manifest
from mercator_pipeline.sources.faostat.publish import build_production, m49_to_iso3


def _manifest() -> Manifest:
    return Manifest(
        dataset_id="faostat:qcl:2026-12-09",
        source_id="faostat",
        title="FAOSTAT: Production: Crops and livestock products",
        public_url="https://www.fao.org/faostat/en/#data/QCL",
        retrieved_at="2026-12-09T13:13:00+00:00",
        query={"updated": "2025-12-31"},
    )


def test_m49_to_iso3():
    assert m49_to_iso3("'076") == "BRA"
    assert m49_to_iso3("156") == "CHN"  # China, mainland
    assert m49_to_iso3("'158") == "TWN"
    assert m49_to_iso3("'810") is None  # URSS: sem ISO3 atual


def test_citation_follows_fao_format():
    c = citation(_manifest())
    assert c == (
        "FAO. 2025. FAOSTAT: Production: Crops and livestock products. Accessed on 09 December 2026. "
        "https://www.fao.org/faostat/en/#data/QCL Licence: CC-BY-4.0."
    )


def test_build_production_skips_aggregates_and_uses_official_world():
    con = duckdb.connect()
    con.execute(
        """create table fao_qcl (area int, m49 varchar, name varchar, item varchar, item_name varchar,
           element varchar, year int, value double, flag varchar)"""
    )
    rows = [
        (5000, "001", "World", "656", "Coffee, green", "5510", 2024, 100.0, "A"),
        (5200, "019", "Americas", "656", "Coffee, green", "5510", 2024, 60.0, "A"),
        (351, "159", "China", "656", "Coffee, green", "5510", 2024, 12.0, "A"),
        (41, "156", "China; mainland", "656", "Coffee, green", "5510", 2024, 10.0, "E"),
        (21, "076", "Brazil", "656", "Coffee, green", "5510", 2024, 30.0, "A"),
        (21, "076", "Brazil", "656", "Coffee, green", "5312", 2024, 20.0, "A"),
    ]
    con.executemany("insert into fao_qcl values (?, ?, ?, ?, ?, ?, ?, ?, ?)", rows)
    p = build_production(con, _manifest(), "coffee", "656")
    assert p["years"] == [2024]
    assert p["world"] == [100]  # agregado oficial, não a soma
    assert set(p["countries"]) == {"BRA", "CHN"}  # sem regiões e sem a "China" agregada
    assert p["countries"]["CHN"]["v"] == [10] and p["countries"]["CHN"]["f"] == "E"
    assert p["unit"] == "t" and p["item"]["code"] == "FAO 656"
    assert p["countries"]["BRA"]["ha"] == [20] and p["countries"]["BRA"]["ac"] == 21
