"""Perfil de comércio do país: tudo o que ele exporta/importa, por capítulo HS2 (data/profile/).

- `profile/<ISO3>.json`: por fluxo e ano, total (soma dos capítulos), capítulos em ordem de valor, 10 maiores parceiros
  (somando todos os capítulos) e posição no mundo. Quem não reportou nada no ano ganha estimativa espelho
  (ADR 0014), com `n` = nº de parceiros.
- `profile/index.json`: anos publicados, nomes dos capítulos (PT da NCM, EN do Comtrade), o dataset de cada
  capítulo × fluxo × ano e os metadados desses datasets (proveniência fica aqui, não no index.json do site, que é
  baixado em toda visita).

Só publica anos com TODOS os capítulos baixados nos dois fluxos: um perfil com metade dos capítulos seria enganoso.
"""

from __future__ import annotations

from collections import defaultdict

import duckdb

from .publish import MIRROR_OF, _reporter_filter

TOP_PARTNERS = 10


def complete_years(chapters: list[str], slugs: set[str], years: list[int]) -> list[int]:
    return [y for y in years if all(f"hs{c}-{f}-{y}" in slugs for c in chapters for f in ("x", "m"))]


def build_profiles(
    con: duckdb.DuckDBPyConnection, years: list[int]
) -> tuple[dict[str, dict], dict[str, str]]:
    """{ISO3: perfil} e rótulos de parceiros não-ISO. Usa trade_flows (capítulos = hs_code de 2 dígitos)."""
    if not years:
        return {}, {}
    ylist = ",".join(str(y) for y in years)
    rep = _reporter_filter().replace("a.", "ra.")
    con.execute(
        f"""create or replace temp table ch as
            select t.* from trade_flows t where length(t.hs_code) = 2 and t.year in ({ylist}) and t.value_usd > 0"""
    )
    con.execute(
        """create temp table if not exists reporters_by_year as
           select distinct t.year, a.iso3 from trade_flows t join areas a on a.code = t.reporter_code
           where a.iso3 is not null"""
    )
    out: dict[str, dict] = defaultdict(lambda: {"x": {}, "m": {}})
    labels: dict[str, str] = {}

    def pkey(iso3: str | None, name: str, code: int) -> str:
        key = iso3 or f"M{code}"
        if len(key) != 3 or not key.isalpha() or not key.isupper():
            labels[key] = name
        return key

    for flow in ("X", "M"):
        k = flow.lower()
        # ---- reportado pelo próprio país ----
        for iso3, year, hs, v in con.execute(
            f"""select ra.iso3, t.year, t.hs_code, sum(t.value_usd)
                from ch t join areas ra on ra.code = t.reporter_code
                where t.flow = ? and t.partner_code = 0 and {rep}
                group by all order by ra.iso3, t.year, sum(t.value_usd) desc""",
            [flow],
        ).fetchall():
            y = out[iso3][k].setdefault(str(year), {"t": 0, "c": [], "p": []})
            y["c"].append([hs, round(v)])
            y["t"] += round(v)
        for iso3, year, p_iso, p_name, p_code, v in con.execute(
            f"""select ra.iso3, t.year, any_value(pa.iso3), any_value(pa.name), min(pa.code), sum(t.value_usd) v
                from ch t join areas ra on ra.code = t.reporter_code join areas pa on pa.code = t.partner_code
                where t.flow = ? and t.partner_code <> 0 and {rep}
                group by ra.iso3, t.year, coalesce(pa.iso3, 'M' || pa.code)
                qualify row_number() over (partition by ra.iso3, t.year order by v desc) <= {TOP_PARTNERS}
                order by ra.iso3, t.year, v desc""",
            [flow],
        ).fetchall():
            if str(year) in out[iso3][k]:
                out[iso3][k][str(year)]["p"].append([pkey(p_iso, p_name, p_code), round(v)])

        # ---- espelho: quem não reportou nada no ano, pelo que os parceiros reportaram ----
        mirror = f"""from ch t join areas pa on pa.code = t.partner_code join areas ra on ra.code = t.reporter_code
                where t.flow = ? and not pa.is_group and regexp_matches(pa.iso3, '^[A-Z]{{3}}$') and {rep}
                  and not exists (select 1 from reporters_by_year r where r.year = t.year and r.iso3 = pa.iso3)"""
        for iso3, year, hs, v in con.execute(
            f"select pa.iso3, t.year, t.hs_code, sum(t.value_usd) {mirror} group by all "
            "order by pa.iso3, t.year, sum(t.value_usd) desc",
            [MIRROR_OF[flow]],
        ).fetchall():
            y = out[iso3][k].setdefault(str(year), {"t": 0, "c": [], "p": []})
            y["c"].append([hs, round(v)])
            y["t"] += round(v)
        for iso3, year, r_iso, r_name, r_code, v, n in con.execute(
            f"""select pa.iso3, t.year, any_value(ra.iso3), any_value(ra.name), min(ra.code), sum(t.value_usd) v,
                       count(*) over (partition by pa.iso3, t.year)
                {mirror} group by pa.iso3, t.year, coalesce(ra.iso3, 'M' || ra.code)
                qualify row_number() over (partition by pa.iso3, t.year order by v desc) <= {TOP_PARTNERS}
                order by pa.iso3, t.year, v desc""",
            [MIRROR_OF[flow]],
        ).fetchall():
            y = out[iso3][k][str(year)]
            y["p"].append([pkey(r_iso, r_name, r_code), round(v)])
            y["n"] = n

    # códigos M49 para o link "verificar": como reporter (dado próprio) e como parceiro (estimativa espelho)
    for col, key in (("reporter_code", "rc"), ("partner_code", "pc")):
        for iso3, code in con.execute(
            f"select a.iso3, min(a.code) from (select distinct {col} c from ch) t join areas a on a.code = t.c "
            "where a.iso3 is not null group by a.iso3"
        ).fetchall():
            if iso3 in out:
                out[iso3][key] = code

    # posição no mundo (reportados + estimados), por fluxo e ano
    for k in ("x", "m"):
        for year in years:
            ranked = sorted(
                ((d[k][str(year)]["t"], iso3) for iso3, d in out.items() if str(year) in d.get(k, {})),
                reverse=True,
            )
            for i, (_, iso3) in enumerate(ranked, 1):
                out[iso3][k][str(year)]["r"] = i
    return dict(out), labels
