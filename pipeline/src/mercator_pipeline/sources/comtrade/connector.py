"""Download de dados do UN Comtrade (API v1).

- A chave vai SEMPRE no header `Ocp-Apim-Subscription-Key`, nunca na URL.
- Plano gratuito: 500 chamadas/dia, até 100 mil registros por chamada (docs/sources/comtrade.md).
- Cada chamada vira um bruto + manifesto (store_raw). Chamadas já feitas são puladas
  (economiza cota), a menos que refresh=True.
"""

from __future__ import annotations

import json
import os
import time
from datetime import UTC, datetime
from urllib.parse import urlencode

import httpx
from dotenv import load_dotenv

from ... import paths
from ...manifest import Manifest, store_raw

SOURCE_ID = "comtrade"
BASE = "https://comtradeapi.un.org"
DATA_URL = f"{BASE}/data/v1/get/C/A/HS"
PREVIEW_URL = f"{BASE}/public/v1/preview/C/A/HS"
REFERENCE = {
    "ref-reporters": f"{BASE}/files/v1/app/reference/Reporters.json",
    "ref-partners": f"{BASE}/files/v1/app/reference/partnerAreas.json",
    "ref-hs": f"{BASE}/files/v1/app/reference/HS.json",
}
# Só o total "puro": sem desdobramento por 2º parceiro, regime aduaneiro ou modal de transporte.
# Sem isso, o mesmo fluxo aparece várias vezes e a soma duplica.
FIXED = {"partner2Code": "0", "customsCode": "C00", "motCode": "0"}
MAX_RECORDS = 100_000
PAUSE_S = 1.2  # limite de taxa do plano gratuito


def _keys() -> list[str]:
    load_dotenv(paths.ROOT / ".env")
    keys = [os.environ.get("COMTRADE_PRIMARY_KEY", ""), os.environ.get("COMTRADE_SECONDARY_KEY", "")]
    keys = [k.strip() for k in keys if k and k.strip()]
    if not keys:
        raise RuntimeError("Defina COMTRADE_PRIMARY_KEY no .env (ver .env.example)")
    return keys


def _existing(slug: str) -> Manifest | None:
    found = sorted(paths.MANIFESTS.glob(f"{SOURCE_ID}__{slug}__*.json"))
    return Manifest.read(found[-1]) if found else None


def _get(client: httpx.Client, url: str, params: dict | None = None, auth: bool = True) -> bytes:
    keys = _keys() if auth else [""]
    last: Exception | None = None
    for attempt in range(4):
        key = keys[attempt % len(keys)]
        headers = {"Ocp-Apim-Subscription-Key": key} if auth else {}
        try:
            r = client.get(url, params=params, headers=headers, timeout=180)
            if r.status_code == 429 or r.status_code >= 500:
                raise httpx.HTTPStatusError(f"HTTP {r.status_code}", request=r.request, response=r)
            r.raise_for_status()
            return r.content
        except httpx.HTTPError as e:  # inclui timeouts
            last = e
            time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"Comtrade falhou após 4 tentativas: {last}")


def fetch_reference(client: httpx.Client, refresh: bool = False) -> list[Manifest]:
    out = []
    for slug, url in REFERENCE.items():
        if not refresh and (m := _existing(slug)):
            out.append(m)
            continue
        content = _get(client, url, auth=False)
        out.append(
            store_raw(
                source_id=SOURCE_ID,
                slug=slug,
                title=f"UN Comtrade reference: {url.rsplit('/', 1)[-1]}",
                public_url=url,
                query={"endpoint": url},
                content=content,
                extension="json",
            )
        )
    return out


def trade_slug(hs: str, flow: str, year: int) -> str:
    return f"hs{hs}-{flow.lower()}-{year}"


def is_stale(m: Manifest, year: int, stale_days: int | None, now: datetime | None = None) -> bool:
    """Anos recentes ainda recebem relatórios: rebaixa se o manifesto tem mais de `stale_days` dias.
    Só vale para os 2 últimos anos completos (anos antigos não mudam mais)."""
    if stale_days is None:
        return False
    now = now or datetime.now(UTC)
    if year < now.year - 2:
        return False
    return (now - datetime.fromisoformat(m.retrieved_at)).days > stale_days


# Capítulos HS2 publicados: 01–97, menos 77 (reservado no HS) e 98/99 (usos nacionais / não especificado).
EXCLUDED_CHAPTERS = {"77", "98", "99"}


def chapters() -> list[str]:
    """Capítulos HS2 a partir da referência HS do próprio Comtrade (fonte única: o manifesto ref-hs)."""
    m = _existing("ref-hs")
    if not m:
        raise RuntimeError("sem referência HS: rode `mercator fetch comtrade` (baixa as referências)")
    rows = json.loads((paths.ROOT / m.files[0].path).read_text())["results"]
    return sorted(r["id"] for r in rows if len(str(r["id"])) == 2 and r["id"] not in EXCLUDED_CHAPTERS)


def needs_fetch(hs: str, flow: str, year: int, refresh: bool = False, stale_days: int | None = None) -> bool:
    """True se fetch_trade vai gastar uma chamada (para respeitar a cota diária)."""
    m = _existing(trade_slug(hs, flow, year))
    return refresh or m is None or is_stale(m, year, stale_days)


def fetch_trade(
    client: httpx.Client, hs: str, flow: str, year: int, refresh: bool = False, stale_days: int | None = None
) -> Manifest:
    """Todos os reporters × todos os parceiros, para um código HS, fluxo (X/M) e ano."""
    slug = trade_slug(hs, flow, year)
    if not needs_fetch(hs, flow, year, refresh, stale_days):
        return _existing(slug)  # type: ignore[return-value]
    params = {"cmdCode": hs, "flowCode": flow, "period": str(year), **FIXED}
    content = _get(client, DATA_URL, params)
    body = json.loads(content)
    if body.get("error"):
        raise RuntimeError(f"Comtrade retornou erro para {slug}: {body['error']}")
    if body.get("count", 0) >= MAX_RECORDS:
        raise RuntimeError(
            f"{slug}: {body['count']} registros, no limite de {MAX_RECORDS}; dividir a consulta"
        )
    flow_name = "exports" if flow == "X" else "imports"
    m = store_raw(
        source_id=SOURCE_ID,
        slug=slug,
        title=f"UN Comtrade: HS {hs}, {flow_name}, {year} (all reporters × partners)",
        # Link público, sem chave: totais de todos os reporters para o mundo.
        public_url=f"{PREVIEW_URL}?{urlencode({**params, 'partnerCode': '0'})}",
        query={"endpoint": DATA_URL, "params": params, "records": body.get("count")},
        content=content,
        extension="json",
        compress=True,  # ~10× menor; read_json do DuckDB lê .json.gz
    )
    time.sleep(PAUSE_S)
    return m
