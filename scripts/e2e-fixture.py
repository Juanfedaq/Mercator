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

    problems = validate_published(OUT)
    for p in problems:
        print("✗", p)
    size = sum(f.stat().st_size for f in OUT.rglob("*") if f.is_file())
    print(f"→ {OUT.relative_to(paths.ROOT)} ({size // 1024} KB)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
