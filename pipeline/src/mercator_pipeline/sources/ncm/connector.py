"""Tabela NCM vigente (Portal Único Siscomex / Receita Federal), JSON público, sem chave.

Só usamos os NOMES dos capítulos (2 dígitos), em português oficial, para rotular os capítulos HS do Comtrade.
Os 2 primeiros níveis da NCM são o Sistema Harmonizado (os capítulos 01–97 coincidem com o HS).
A tabela é um ato oficial (Resolução Gecex): domínio público (Lei 9.610/98, art. 8º, IV).
"""

from __future__ import annotations

import gzip
import json

import httpx

from ... import paths
from ...manifest import Manifest, store_raw

SOURCE_ID = "ncm"
URL = "https://portalunico.siscomex.gov.br/classif/api/publico/nomenclatura/download/json?perfil=PUBLICO"
PUBLIC_URL = "https://portalunico.siscomex.gov.br/classif/#/sumario?perfil=publico"


def fetch_ncm(client: httpx.Client, refresh: bool = False) -> Manifest:
    r = client.get(URL, timeout=180, follow_redirects=True)
    r.raise_for_status()
    doc = r.json()
    edition = {"ato": doc.get("Ato"), "vigencia": doc.get("Data_Ultima_Atualizacao_NCM")}
    found = sorted(paths.MANIFESTS.glob(f"{SOURCE_ID}__ncm__*.json"))
    if found and not refresh:
        last = Manifest.read(found[-1])
        if all(last.query.get(k) == v for k, v in edition.items()):
            return last
    return store_raw(
        source_id=SOURCE_ID,
        slug="ncm",
        title=f"Nomenclatura Comum do Mercosul (NCM), {edition['ato']}",
        public_url=PUBLIC_URL,
        query={**edition, "url": URL},
        content=r.content,
        extension="json",
        compress=True,
    )


def chapter_names(m: Manifest) -> dict[str, str]:
    """{'01': 'Animais vivos', ...}: só os capítulos, sem o ponto final da tabela."""
    raw = (paths.ROOT / m.files[0].path).read_bytes()
    doc = json.loads(gzip.decompress(raw) if m.files[0].path.endswith(".gz") else raw)
    return {
        n["Codigo"]: n["Descricao"].strip().rstrip(".")
        for n in doc["Nomenclaturas"]
        if len(n["Codigo"]) == 2 and n["Codigo"].isdigit()
    }
