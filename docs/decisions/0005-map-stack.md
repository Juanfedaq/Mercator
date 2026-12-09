# 0005 — Mapa: D3-geo + Equal Earth + Natural Earth, deck.gl para fluxos

- **Status:** Aceito
- **Data:** 2026-12-09

## Contexto
O pedido é um mapa-múndi planificado, muito visual, com cores por país (choropleth) e fluxos entre países.

## Decisão
- **D3-geo** para projeção e renderização (SVG para países e interação, Canvas se a performance exigir).
- Projeção **Equal Earth**, que preserva áreas. A projeção de Mercator distorce tamanhos e, apesar
  do nome do projeto, não é a usada.
- Fronteiras **Natural Earth** 1:50m em TopoJSON (domínio público).
- Arcos de fluxo com **deck.gl** (WebGL) quando o volume passar do que o SVG aguenta.

## Alternativas consideradas
- **MapLibre/Leaflet** (tiles): pensados para mapas navegáveis com zoom de rua. Para um planisfério
  temático, D3 dá mais controle visual.

## Consequências
- Mapeamento explícito entre os códigos do Comtrade (M49) e o ISO3 do Natural Earth, em `registry/`.
- Territórios disputados seguem a convenção do Natural Earth, com nota na metodologia.
