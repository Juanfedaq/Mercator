"""Dados espelho (ADR 0014): só para quem não reportou nada no ano; nunca substitui valor reportado."""

import duckdb

from mercator_pipeline.sources.comtrade.publish import build_slice

DS_X = "comtrade:hs2709-x-2023:2026-12-09"
DS_M = "comtrade:hs2709-m-2023:2026-12-09"
DS_OTHER = "comtrade:hs0901-x-2023:2026-12-09"


def _con():
    con = duckdb.connect()
    con.execute("create table areas(code int primary key, iso3 varchar, name varchar, is_group bool)")
    con.executemany(
        "insert into areas values (?, ?, ?, ?)",
        [
            (0, "W00", "World", True),
            (156, "CHN", "China", False),
            (699, "IND", "India", False),
            (356, "IND", "India (...1974)", False),
            (643, "RUS", "Russian Federation", False),
            (12, "DZA", "Algeria", False),
            (682, "SAU", "Saudi Arabia", False),
        ],
    )
    con.execute(
        """create table trade_flows(year int, reporter_code int, partner_code int, flow varchar, hs_code varchar,
           hs_rev varchar, value_usd double, net_weight_kg double, is_reported bool, dataset_id varchar)"""
    )
    rows = [
        # SAU reporta a própria exportação
        (682, 0, "X", 100.0, 10.0, DS_X),
        (682, 156, "X", 100.0, 10.0, DS_X),
        # CHN e IND reportam importações: de SAU, RUS (não reporta) e DZA (reportou OUTRO produto no ano)
        (156, 0, "M", 160.0, 16.0, DS_M),
        (156, 682, "M", 90.0, 9.0, DS_M),
        (156, 643, "M", 50.0, 5.0, DS_M),
        (156, 12, "M", 20.0, 2.0, DS_M),
        (699, 0, "M", 30.0, None, DS_M),
        (699, 643, "M", 30.0, None, DS_M),
    ]
    con.executemany(
        "insert into trade_flows values (2023, ?, ?, ?, '2709', 'H6', ?, ?, true, ?)",
        [(r, p, f, v, kg, ds) for r, p, f, v, kg, ds in rows],
    )
    # Argélia reportou café no ano: é reporter, então não ganha estimativa de petróleo
    con.execute(
        f"insert into trade_flows values (2023, 12, 0, 'X', '0901', 'H6', 1, null, true, '{DS_OTHER}')"
    )
    return con


def test_mirror_only_for_non_reporters():
    s = build_slice(_con(), "2709", 2023)
    rus = s["countries"]["RUS"]
    assert rus["x"] == [80, None]  # 50 (CHN) + 30 (IND); peso nulo porque a Índia não informou
    assert rus["xn"] == 2 and rus["pc"] == 643 and "rc" not in rus
    assert rus["xp"] == [["CHN", 50], ["IND", 30]]
    assert "DZA" not in s["countries"]  # reportou outro produto: ausência = zero, não estimativa
    assert s["countries"]["SAU"]["x"] == [100, 10] and "xn" not in s["countries"]["SAU"]
    mirror = s["flows"]["x"]["mirror"]
    assert mirror == {"dataset_ids": [DS_M], "total": 80.0, "countries": 1}
    assert s["flows"]["x"]["total"] == 100.0 and s["flows"]["x"]["dataset_id"] == DS_X
