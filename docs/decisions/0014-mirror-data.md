# 0014 — Dados espelho para países que não reportaram, rotulados "derivado"

- **Status:** Aceito (substitui o item 4 da [ADR 0009](0009-comtrade-usage.md))
- **Data:** 2026-12-10

## Contexto
A ADR 0009 mostrava só o que cada país reportou: quem não reportou ficava sem cor. Isso apaga do mapa exportadores
centrais. A Rússia não reporta ao Comtrade desde 2022 (em 2023, cerca de US$ 122 bi de petróleo bruto, 3º do mundo).
Líbia, Argélia e Venezuela também ficam de fora. No ano mais recente, ainda incompleto, faltam Emirados, Iraque e
Catar (este, cerca de US$ 33 bi de GNL em 2025). Para quem olha o mapa, "sem cor" parece "não exporta", o que é falso.

## Decisão
Um país que **não reportou nada ao Comtrade no ano** (em nenhum produto que baixamos) ganha uma estimativa espelho
a partir do que os **parceiros** reportaram:

- exportação estimada = soma das importações que os parceiros declararam vindas dele;
- importação estimada = soma das exportações que os parceiros declararam para ele;
- os 5 maiores parceiros são os que mais declararam; o peso só aparece se todos os parceiros o informaram.

O valor **reportado pelo próprio país nunca é substituído**. A estimativa não corrige discrepâncias (ADR 0002):
ela só preenche o vazio de quem não reportou.

Na publicação (`comtrade/publish.py`, `schema/trade-slice.schema.json`):

- o país ganha `xn`/`mn`, o nº de parceiros que compõem a estimativa (que também marca o fluxo como espelho);
- ganha também `pc`, o M49 do país como parceiro;
- o fluxo ganha `mirror {dataset_ids, total, countries}`.

A proveniência continua primária: os `dataset_id` são os manifestos do Comtrade do fluxo oposto.

No site, todo valor espelho aparece como **"derivado"**:

- hachura (linha escura + clara) sobre a cor do mapa, legenda própria e "≈" no ranking;
- selo "Derivado" no painel do país, com o nº de parceiros e link para a metodologia;
- o link "verificar" abre os registros dos parceiros filtrados por `partnerCode`.

Participações e o total mundial passam a ser reportado + estimado. O cartão mostra as duas parcelas.

## Alternativas consideradas
- **Manter em branco (ADR 0009)**: honesto, mas engana pela ausência; os maiores casos são justamente os mais
  relevantes (sanções, conflitos, atraso).
- **CEPII BACI** (reconciliado): cobre tudo, mas é fonte derivada de terceiros e atrasada ~2 anos; a estimativa
  espelho usa os mesmos dados primários já baixados e é verificável registro a registro.
- **Estimar também quem reportou só parte** (ex.: ausência num produto específico): ausência de um país que reportou
  o ano é, em geral, zero; estimar ali criaria fluxos fantasmas por erros de classificação dos parceiros.
- **Ajustar CIF → FOB** (descontar ~5–10% de frete e seguro): o fator varia por produto e rota; preferimos não
  inventar um número e explicar o viés na metodologia.

## Consequências
- O mapa passa a mostrar os grandes exportadores sancionados ou atrasados, com rótulo claro.
- Vieses documentados: importações CIF puxam a estimativa para cima; parceiros que também não reportaram puxam
  para baixo; no ano corrente, com menos parceiros, a estimativa tende a ficar baixa.
- "Quem reportou no ano" é calculado sobre os dados baixados. Com os capítulos HS2 (Fase 2) isso equivale a
  "reportou ao Comtrade naquele ano".
- Território pequeno pode aparecer com estimativa de 1 parceiro; o nº de parceiros está sempre visível.
