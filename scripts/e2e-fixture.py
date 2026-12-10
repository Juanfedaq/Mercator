"""Gera e2e/fixtures/data: recorte pequeno e VÁLIDO dos dados publicados, para os testes de interface no CI
(o CI não tem os brutos nem as chaves). Rode depois de `mercator build`, quando o formato dos dados mudar:

    cd pipeline && uv run python ../scripts/e2e-fixture.py

Recorte: café (HS 0901, todos os anos) no comércio; café (FAOSTAT) e minério de ferro (USGS) na produção;
preços inteiros. O índice é filtrado e validado contra schema/ (inclusive a proveniência).
"""

import json
import shutil
import sys

from mercator_pipeline import paths
from mercator_pipeline.validate import validate_published

SRC = paths.WEB_DATA
OUT = paths.ROOT / "e2e" / "fixtures" / "data"
HS = ["0901"]
PRODUCTION = ["coffee", "iron-ore"]
PROFILES = ["BRA", "RUS", "COL"]


def _profiles() -> None:
    """Perfis de alguns países + índice do perfil só com os datasets que eles citam."""
    src = SRC / "profile"
    if not (src / "index.json").is_file():
        return
    (OUT / "profile").mkdir()
    pidx = json.loads((src / "index.json").read_text())
    need: dict[str, dict[str, set[str]]] = {"x": {}, "m": {}}
    for iso3 in PROFILES:
        f = src / f"{iso3}.json"
        shutil.copy(f, OUT / "profile" / f.name)
        d = json.loads(f.read_text())
        for flow in ("x", "m"):
            for y, row in d[flow].items():
                need[flow].setdefault(y, set()).update(c for c, _ in row["c"])
    pidx["ds"] = {
        f: {y: {c: i for c, i in chs.items() if c in need[f].get(y, ())} for y, chs in ys.items()}
        for f, ys in pidx["ds"].items()
    }
    cited = {pidx["names_dataset_id"]} | {
        i for ys in pidx["ds"].values() for chs in ys.values() for i in chs.values()
    }
    pidx["datasets"] = {k: v for k, v in pidx["datasets"].items() if k in cited}
    (OUT / "profile" / "index.json").write_text(json.dumps(pidx, ensure_ascii=False, separators=(",", ":")))


def main() -> int:
    index = json.loads((SRC / "index.json").read_text())
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "production").mkdir(parents=True)
    cited: set[str] = set()

    for hs in HS:
        for f in sorted((SRC / "trade" / hs).glob("*.json")):
            dest = OUT / "trade" / hs / f.name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(f, dest)
            for fl in json.loads(f.read_text())["flows"].values():
                cited |= {fl["dataset_id"], *fl.get("mirror", {}).get("dataset_ids", [])}
    for pid in PRODUCTION:
        f = SRC / "production" / f"{pid}.json"
        shutil.copy(f, OUT / "production" / f.name)
        d = json.loads(f.read_text())
        cited |= {d["dataset_id"], *d.get("ds", [])}
    shutil.copy(SRC / "prices.json", OUT / "prices.json")
    cited.add(json.loads((SRC / "prices.json").read_text())["dataset_id"])

    index["products"] = [p for p in index["products"] if p["hs"] in HS]
    index["production"] = [p for p in index["production"] if p["id"] in PRODUCTION]
    index["datasets"] = {k: v for k, v in index["datasets"].items() if k in cited}
    used = {d["source"] for d in index["datasets"].values()}
    index["sources"] = {k: v for k, v in index["sources"].items() if k in used}
    (OUT / "index.json").write_text(json.dumps(index, ensure_ascii=False, separators=(",", ":")))

    _profiles()
    problems = validate_published(OUT)
    for p in problems:
        print("✗", p)
    size = sum(f.stat().st_size for f in OUT.rglob("*") if f.is_file())
    print(f"→ {OUT.relative_to(paths.ROOT)} ({size // 1024} KB)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
