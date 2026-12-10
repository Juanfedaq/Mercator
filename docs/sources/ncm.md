# Nomenclatura Comum do Mercosul (`ncm`)

> Entrada correspondente: `registry/sources.yaml` → `ncm`

## O que é
É a tabela oficial de classificação de mercadorias do Mercosul, mantida no Brasil pela Receita Federal e publicada
no Portal Único Siscomex. A NCM vigente é aprovada por ato oficial (hoje a Resolução Gecex nº 926/2026).
Os 6 primeiros dígitos da NCM são o Sistema Harmonizado (HS), então os capítulos (2 dígitos) coincidem com os do HS.

**Uso no Mercator:** só os **nomes dos capítulos em português**, que rotulam os capítulos HS do Comtrade no perfil
do país. Nenhum número do site vem daqui. Em inglês, os nomes vêm da tabela de referência HS do próprio Comtrade.

## Cobertura
- 96 capítulos (01–97; o 77 é reservado no HS e não existe).
- Edição vigente na data da coleta (o JSON traz `Ato` e `Data_Ultima_Atualizacao_NCM`).

## Acesso
- Download: `GET https://portalunico.siscomex.gov.br/classif/api/publico/nomenclatura/download/json?perfil=PUBLICO`.
- Sem autenticação. O JSON tem ~3 MB; é gravado compactado (~240 KB).
- `uv run mercator fetch ncm` baixa e só grava um manifesto novo se o ato ou a vigência mudaram.

## Licença e citação
É ato oficial, logo não é protegido por direito autoral (Lei 9.610/98, art. 8º, IV: "os textos de tratados ou
convenções, leis, decretos, regulamentos, decisões judiciais e demais atos oficiais").
Consultado em https://www.planalto.gov.br/ccivil_03/leis/l9610.htm em 2026-12-10.
Citação sugerida: "Nomenclatura Comum do Mercosul (NCM), Receita Federal / Portal Único Siscomex".

## Como gerar o link público
`public_url` = página pública de Classificação Fiscal do Portal Único: https://portalunico.siscomex.gov.br/classif/#/sumario?perfil=publico.
É um app em JavaScript, com consulta por código.

## Armadilhas conhecidas
- As descrições terminam com ponto final; o conector remove.
- Os nomes oficiais de alguns capítulos são longos (ex.: 86, com mais de 150 caracteres). O site corta com reticências e
  mostra o nome completo no `title`.
- O JSON mistura todos os níveis (`01`, `01.01`, `0101.2`, `0101.21.00`). Capítulo = código de 2 dígitos.

## Histórico
- 2026-12-10: ficha criada (rótulos em PT para o perfil do país por capítulo HS).
