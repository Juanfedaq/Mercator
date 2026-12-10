"""CLI do pipeline: `uv run mercator <comando>`."""

from __future__ import annotations

import argparse
import sys

from . import paths
from .manifest import Manifest
from .registry import load_sources, validate_sources


def cmd_check(_: argparse.Namespace) -> int:
    """Valida registry, manifestos (schema) e, se houver, o que foi publicado (schema + proveniência). Roda no CI."""
    from .validate import validate_manifests, validate_published

    sources = load_sources()
    problems = validate_sources(sources) + validate_manifests() + validate_published()
    for f in sorted(paths.MANIFESTS.glob("*.json")):
        m = Manifest.read(f)
        if m.source_id not in sources:
            problems.append(f"{f.name}: source_id desconhecido {m.source_id!r}")
    for p in problems:
        print(f"✗ {p}")
    print(f"{len(sources)} fontes, {len(problems)} problema(s)")
    return 1 if problems else 0


def _years(spec: str) -> list[int]:
    if spec == "recent":  # os 5 últimos anos completos
        from datetime import date

        y = date.today().year
        return list(range(y - 5, y))
    if "-" in spec:
        a, b = spec.split("-")
        return list(range(int(a), int(b) + 1))
    return [int(y) for y in spec.split(",")]


def cmd_fetch(args: argparse.Namespace) -> int:
    import httpx

    from .build import trade_products
    from .sources.comtrade import fetch_reference, fetch_trade
    from .sources.comtrade.connector import chapters, needs_fetch

    if args.source == "wb-pinksheet":
        from .sources.wb_pinksheet.connector import fetch_monthly

        with httpx.Client() as client:
            m = fetch_monthly(client, url=args.url, refresh=args.refresh)
        print(f"  ✓ {m.dataset_id}  ({m.query.get('edition')})")
        return 0
    if args.source == "eia":
        from .sources.eia.connector import fetch_intl

        with httpx.Client() as client:
            m = fetch_intl(client, refresh=args.refresh)
        print(f"  ✓ {m.dataset_id}  (edição {m.query.get('updated')})")
        return 0
    if args.source == "usgs-mcs":
        from .build import reg_commodities
        from .sources.usgs_mcs.connector import FIRST_LEGACY, fetch_legacy, fetch_mcs

        with httpx.Client() as client:
            m = fetch_mcs(client, refresh=args.refresh)
            print(f"  ✓ {m.dataset_id}  (MCS{m.query.get('edition')})")
            chapters = sorted(
                {
                    p["usgs-mcs"]["chapter"]
                    for c in reg_commodities()
                    for p in c.get("production", [])
                    if "usgs-mcs" in p
                }
            )
            for edition in range(FIRST_LEGACY, int(m.query["edition"])):
                for ch in chapters:
                    lm = fetch_legacy(client, edition, ch)
                    print(
                        f"  {'✓' if lm else '·'} MCS{edition} {ch}  {lm.dataset_id if lm else '(não encontrado)'}"
                    )
        return 0
    if args.source == "ncm":
        from .sources.ncm.connector import fetch_ncm

        with httpx.Client() as client:
            m = fetch_ncm(client, refresh=args.refresh)
        print(f"  ✓ {m.dataset_id}  ({m.query.get('ato')})")
        return 0
    if args.source == "faostat":
        from .sources.faostat.connector import fetch_qcl

        with httpx.Client() as client:
            m = fetch_qcl(client, refresh=args.refresh)
        print(f"  ✓ {m.dataset_id}  (edição {m.query.get('updated')})")
        return 0
    if args.source != "comtrade":
        print(f"fonte sem conector: {args.source}")
        return 1
    with httpx.Client() as client:
        for m in fetch_reference(client, refresh=args.refresh):
            print(f"  ✓ {m.dataset_id}")
        codes = chapters() if args.chapters else [p["hs"] for p in trade_products()]
        calls = 0
        for hs in codes:
            for year in _years(args.years):
                for flow in ("X", "M"):
                    if needs_fetch(hs, flow, year, args.refresh, args.stale_days):
                        if args.max_calls is not None and calls >= args.max_calls:
                            print(
                                f"  … parou em {calls} chamadas (--max-calls); rode de novo amanhã para continuar"
                            )
                            return 0
                        calls += 1
                    m = fetch_trade(client, hs, flow, year, refresh=args.refresh, stale_days=args.stale_days)
                    print(f"  ✓ {m.dataset_id}  ({m.query.get('records')} registros)")
        print(f"  {calls} chamadas à API nesta execução")
    return 0


def cmd_build(_: argparse.Namespace) -> int:
    from .build import build

    index = build()
    for p in index["products"]:
        print(
            f"  ✓ HS {p['hs']}  anos {p['years'][0]}–{p['years'][-1]}  padrão {p['defaultYear']}  {p['coverage']}"
        )
    for p in index["production"]:
        print(
            f"  ✓ produção {p['id']}  {p['years'][0]}–{p['latest']}  ({p['source']}, HS {','.join(p['hs'])})"
        )
    print(f"→ {paths.WEB_DATA}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="mercator")
    sub = parser.add_subparsers(required=True)
    sub.add_parser("check", help="valida registry e manifestos").set_defaults(func=cmd_check)
    f = sub.add_parser("fetch", help="baixa brutos de uma fonte (pula o que já existe)")
    f.add_argument("source")
    f.add_argument(
        "--years", default="2020-2024", help="ex.: 2020-2024, 2022,2023 ou recent (5 últimos anos completos)"
    )
    f.add_argument("--refresh", action="store_true", help="baixa de novo mesmo se já existir")
    f.add_argument(
        "--chapters", action="store_true", help="comtrade: todos os capítulos HS2 (não só o registry)"
    )
    f.add_argument("--max-calls", type=int, help="comtrade: para após N chamadas à API (cota: 500/dia)")
    f.add_argument(
        "--stale-days",
        type=int,
        default=None,
        help="comtrade: rebaixa os 2 últimos anos se o manifesto tiver mais de N dias (relatórios atrasados)",
    )
    f.add_argument("--url", help="wb-pinksheet: link da planilha, se a descoberta automática falhar")
    f.set_defaults(func=cmd_fetch)
    sub.add_parser("build", help="normaliza e publica os JSON do site").set_defaults(func=cmd_build)
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
