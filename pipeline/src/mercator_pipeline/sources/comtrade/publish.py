"""Tabelas canônicas → JSON fatiado para o site (apps/web/public/data/trade/).

Licença (ADR 0009): publicamos só AGREGADOS e derivados (total por país, 5 maiores
parceiros, participação), nunca os registros brutos.

Dados espelho (ADR 0014): país que não reportou NADA ao Comtrade no ano ganha uma estimativa a partir do que os
parceiros reportaram (exportação = importações dos parceiros vindas dele; importação = exportações dos parceiros
para ele). Valor reportado nunca é substituído. O site marca como "derivado".
"""

from __future__ import annotations

import duckdb

from .normalize import GROUP_ALLOWLIST

TOP_PARTNERS = 5
MIRROR_OF = {"X": "M", "M": "X"}  # fluxo estimado ← fluxo reportado pelos parceiros


def _reporter_filter() -> str:
    allow = ",".join(str(c) for c in GROUP_ALLOWLIST) or "-1"
    return f"(not a.is_group or a.code in ({allow}))"


def build_slice(con: duckdb.DuckDBPyConnection, hs: str, year: int) -> dict:
    flows: dict[str, dict] = {}
    countries: dict[str, dict] = {}
    labels: dict[str, str] = {}

    for flow in ("X", "M"):
        k = flow.lower()
        totals = con.execute(
            f"""select a.iso3, t.reporter_code, t.value_usd, t.net_weight_kg, t.dataset_id
                from trade_flows t join areas a on a.code = t.reporter_code
                where t.hs_code = ? and t.year = ? and t.flow = ? and t.partner_code = 0
                  and {_reporter_filter()} and t.value_usd > 0""",
            [hs, year, flow],
        ).fetchall()
        if not totals:
            continue
        flows[k] = {
            "dataset_id": totals[0][4],
            "total": sum(r[2] for r in totals),
            "reporters": len(totals),
        }
        for iso3, code, value, kg, _ in totals:
            c = countries.setdefault(iso3, {"rc": code})
            c[k] = [round(value), round(kg) if kg else None]

        partners = con.execute(
            f"""select ra.iso3, pa.iso3, pa.name, pa.code, t.value_usd,
                       row_number() over (partition by t.reporter_code order by t.value_usd desc) as rk
                from trade_flows t
                join areas ra on ra.code = t.reporter_code
                join areas pa on pa.code = t.partner_code
                where t.hs_code = ? and t.year = ? and t.flow = ? and t.partner_code <> 0
                  and {_reporter_filter().replace("a.", "ra.")} and t.value_usd > 0
                qualify rk <= {TOP_PARTNERS}
                order by ra.iso3, rk""",
            [hs, year, flow],
        ).fetchall()
        for rep, p_iso, p_name, p_code, value, _ in partners:
            if rep not in countries:
                continue
            key = p_iso or f"M{p_code}"
            if len(key) != 3 or not key.isalpha() or not key.isupper():
                labels[key] = p_name
            countries[rep].setdefault(f"{k}p", []).append([key, round(value)])

        _add_mirror(con, hs, year, flow, flows, countries, labels)

    for iso3, name in con.execute(
        f"select a.iso3, a.name from areas a where a.is_group and a.code in "
        f"({','.join(str(c) for c in GROUP_ALLOWLIST)})"
    ).fetchall():
        labels[iso3] = name

    return {"hs": hs, "year": year, "flows": flows, "countries": countries, "labels": labels}


def _add_mirror(con, hs, year, flow, flows, countries, labels) -> None:
    """Estimativa espelho do fluxo `flow` para os países sem nenhum dado reportado no ano (ver ADR 0014)."""
    k = flow.lower()
    # quem reportou QUALQUER coisa no ano (país × ano); calculado uma vez por build
    con.execute(
        """create temp table if not exists reporters_by_year as
           select distinct t.year, a.iso3 from trade_flows t join areas a on a.code = t.reporter_code
           where a.iso3 is not null"""
    )
    rows = con.execute(
        f"""with reporters as (select iso3 from reporters_by_year where year = ?),
            m as (
                select pa.iso3 as country, pa.code as pcode, ra.iso3 as partner, ra.name as pname, ra.code as rcode,
                       t.value_usd as v, t.net_weight_kg as kg, t.dataset_id
                from trade_flows t
                join areas pa on pa.code = t.partner_code
                join areas ra on ra.code = t.reporter_code
                where t.hs_code = ? and t.year = ? and t.flow = ? and t.value_usd > 0
                  and not pa.is_group and regexp_matches(pa.iso3, '^[A-Z]{{3}}$')
                  and {_reporter_filter().replace("a.", "ra.")}
                  and pa.iso3 not in (select iso3 from reporters))
            select country, partner, pname, rcode, sum(v), sum(kg), count(kg), count(*), list(distinct dataset_id),
                   min(pcode)
            from m group by country, partner, pname, rcode order by country, sum(v) desc""",
        [year, hs, year, MIRROR_OF[flow]],
    ).fetchall()
    if not rows:
        return
    datasets: set[str] = set()
    by_country: dict[str, list] = {}
    pcode: dict[str, int] = {}
    for country, partner, pname, rcode, v, kg, n_kg, n, ds, pc in rows:
        by_country.setdefault(country, []).append((partner, pname, rcode, v, kg if n_kg == n else None))
        datasets.update(ds)
        pcode[country] = min(pc, pcode.get(country, pc))
    total = 0.0
    for country, parts in by_country.items():
        value = sum(p[3] for p in parts)
        kg = None if any(p[4] is None for p in parts) else sum(p[4] for p in parts)
        total += value
        c = countries.setdefault(country, {})
        c["pc"] = pcode[
            country
        ]  # M49 como PARCEIRO: o link "verificar" filtra os dados dos parceiros por ele
        c[k] = [round(value), round(kg) if kg else None]
        c[f"{k}n"] = len(parts)  # nº de parceiros que compõem a estimativa (marca o fluxo como espelho)
        top = []
        for partner, pname, rcode, v, _ in parts[:TOP_PARTNERS]:
            key = partner or f"M{rcode}"
            if len(key) != 3 or not key.isalpha() or not key.isupper():
                labels[key] = pname
            top.append([key, round(v)])
        c[f"{k}p"] = top
    flows[k]["mirror"] = {"dataset_ids": sorted(datasets), "total": total, "countries": len(by_country)}


def coverage(con: duckdb.DuckDBPyConnection, hs: str) -> dict[int, int]:
    """Nº de reporters com exportação > 0 por ano (para escolher o ano padrão)."""
    rows = con.execute(
        """select year, count(*) from trade_flows
           where hs_code = ? and flow = 'X' and partner_code = 0 and value_usd > 0 group by year""",
        [hs],
    ).fetchall()
    return dict(rows)


PARTIAL = 0.9  # ano com menos de 90% dos reporters do melhor ano = "parcial"


def default_year(cov: dict[int, int], threshold: float = PARTIAL) -> int:
    """Ano mais recente cuja cobertura é ≥ 90% da melhor — evita abrir num ano ainda incompleto."""
    best = max(cov.values())
    best_year = max(y for y, n in cov.items() if n == best)
    # anos após o de maior cobertura e abaixo do limiar ainda estão chegando: não abrir neles
    return max(y for y, n in cov.items() if y <= best_year or n >= threshold * best)
