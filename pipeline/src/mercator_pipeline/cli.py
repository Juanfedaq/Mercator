"""CLI do pipeline: `uv run mercator <comando>`."""

from __future__ import annotations

import argparse
import sys

from . import paths
from .manifest import Manifest
from .registry import load_sources, validate_sources


def cmd_check(_: argparse.Namespace) -> int:
    """Valida registry e manifestos. Roda no CI."""
    sources = load_sources()
    problems = validate_sources(sources)
    for f in sorted(paths.MANIFESTS.glob("*.json")):
        m = Manifest.read(f)
        if m.source_id not in sources:
            problems.append(f"{f.name}: source_id desconhecido {m.source_id!r}")
    for p in problems:
        print(f"✗ {p}")
    print(f"{len(sources)} fontes, {len(problems)} problema(s)")
    return 1 if problems else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="mercator")
    sub = parser.add_subparsers(required=True)
    sub.add_parser("check", help="valida registry e manifestos").set_defaults(func=cmd_check)
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
