"""Formato comum de produção publicado em data/production/{id}.json (todas as fontes).

{ id, commodity, source, dataset_id, item: {code, name}, unit, years, world, others?,
  countries: { ISO3: { v: [...], f: "AE-…", ha?: [...], y?: [...], ac?: int } } }

`v` alinha com `years`. `f` tem um caractere por ano: A oficial, E estimado, I imputado, X externo,
M ausente, "-" sem flag. `world` é o total mundial OFICIAL da fonte (não a soma dos países).
`others` (USGS) é o agregado "Other countries" da fonte, que não vai para o mapa.
`ds` (opcional) é o dataset_id de cada ano, quando os anos vêm de edições diferentes (USGS).
"""

from __future__ import annotations

from dataclasses import dataclass, field

import pycountry

START = 2000  # mapa com fronteiras atuais: antes disso há muitas entidades históricas


def iso3_from_numeric(code: str) -> str | None:
    """M49 de país coincide com ISO 3166-1 numérico; entidades históricas não têm ISO3 atual."""
    c = pycountry.countries.get(numeric=code.lstrip("'").zfill(3))
    return c.alpha_3 if c else None


def is_iso3(code: str) -> bool:
    return pycountry.countries.get(alpha_3=code) is not None


@dataclass
class Series:
    id: str
    commodity: str
    source: str
    dataset_id: str
    code: str  # rótulo curto da série na fonte, ex.: "FAO 656"
    name: str  # nome oficial na fonte
    unit: str  # "t" ou "bbl/d"
    years: list[int]
    world: dict[int, float] = field(default_factory=dict)
    others: dict[int, float] = field(default_factory=dict)
    values: dict[str, dict[str, dict[int, float]]] = field(default_factory=dict)  # iso3 → key → ano → valor
    flags: dict[str, dict[int, str]] = field(default_factory=dict)
    extra: dict[str, dict] = field(default_factory=dict)  # iso3 → campos fixos (ex.: ac)
    year_datasets: dict[int, str] = field(default_factory=dict)  # quando cada ano vem de uma edição

    def put(self, iso3: str, year: int, value: float | None, key: str = "v", flag: str = "") -> None:
        if value is None or year not in self.years:
            return
        self.values.setdefault(iso3, {}).setdefault(key, {})[year] = value
        if key == "v" and flag:
            self.flags.setdefault(iso3, {})[year] = flag

    def to_json(self) -> dict:
        ys = self.years

        def arr(d: dict[int, float]) -> list:
            return [None if d.get(y) is None else round(d[y]) for y in ys]

        countries = {}
        for iso3, keys in sorted(self.values.items()):
            if "v" not in keys:
                continue
            c: dict = {"v": arr(keys["v"])}
            c["f"] = "".join(self.flags.get(iso3, {}).get(y) or "-" for y in ys)
            for k, d in keys.items():
                if k != "v":
                    c[k] = arr(d)
            c.update(self.extra.get(iso3, {}))
            countries[iso3] = c
        out = {
            "id": self.id,
            "commodity": self.commodity,
            "source": self.source,
            "dataset_id": self.dataset_id,
            "item": {"code": self.code, "name": self.name},
            "unit": self.unit,
            "years": ys,
            "world": arr(self.world),
            "countries": countries,
        }
        if self.others:
            out["others"] = arr(self.others)
        if self.year_datasets:
            out["ds"] = [self.year_datasets.get(y, self.dataset_id) for y in ys]
        return out
