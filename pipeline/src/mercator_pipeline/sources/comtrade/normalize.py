"""Brutos do Comtrade → tabelas canônicas no DuckDB."""

from __future__ import annotations

import json

import duckdb

from ... import paths
from ...manifest import Manifest

# Reporters que são grupos no Comtrade mas representam um território real que reporta.
# 490 = "Other Asia, nes" (na prática, Taiwan). Sem ele, rankings ficariam incompletos.
GROUP_ALLOWLIST = {490}


def _raw(m: Manifest) -> dict:
    return json.loads((paths.ROOT / m.files[0].path).read_text())


def load_areas(con: duckdb.DuckDBPyConnection, reporters: Manifest, partners: Manifest) -> None:
    rows: dict[int, tuple] = {}
    for r in _raw(partners)["results"]:
        iso = (r.get("PartnerCodeIsoAlpha3") or "").strip()
        rows[r["id"]] = (r["id"], iso, r["text"], bool(r["isGroup"]))
    for r in _raw(reporters)["results"]:
        iso = (r.get("reporterCodeIsoAlpha3") or "").strip()
        rows[r["id"]] = (r["id"], iso, r["text"], bool(r["isGroup"]))
    con.execute(
        "create or replace table areas(code int primary key, iso3 varchar, name varchar, is_group bool)"
    )
    con.executemany("insert into areas values (?, ?, ?, ?)", list(rows.values()))


def load_hs(con: duckdb.DuckDBPyConnection, hs_ref: Manifest) -> None:
    con.execute("create or replace table hs_codes(code varchar primary key, description varchar)")
    rows = [(r["id"], r["text"]) for r in _raw(hs_ref)["results"] if r["id"].isdigit()]
    con.executemany("insert into hs_codes values (?, ?)", rows)


def load_trade(con: duckdb.DuckDBPyConnection, manifests: list[Manifest]) -> None:
    con.execute(
        """create or replace table trade_flows(
            year int, reporter_code int, partner_code int, flow varchar, hs_code varchar,
            hs_rev varchar, value_usd double, net_weight_kg double, is_reported bool, dataset_id varchar)"""
    )
    for m in manifests:
        path = paths.ROOT / m.files[0].path
        con.execute(
            f"""insert into trade_flows
            select r.refYear, r.reporterCode, r.partnerCode, r.flowCode, r.cmdCode,
                   r.classificationCode, r.primaryValue, nullif(r.netWgt, 0), r.isReported, ?
            from (select unnest(data) as r
                  from read_json('{path}', maximum_object_size=536870912))
            where r.partner2Code = 0 and r.customsCode = 'C00' and r.motCode = 0""",
            [m.dataset_id],
        )
