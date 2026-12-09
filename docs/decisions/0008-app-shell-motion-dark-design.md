# 0008 — App de tela única, animações e tema escuro

- **Status:** Aceito
- **Data:** 2026-12-09

## Contexto
O pedido: animações nas transições de tela e nos hovers, o mínimo possível de "trocas de página",
visual escuro e cuidado forte de UX/UI.

## Decisão
1. **O mapa nunca desmonta.** Ele vive no layout (`app/layouts/default.vue`). Toda "página"
   (país, produto, metodologia, sobre) é um **painel ou folha sobre o mapa**, controlado pela rota.
   A navegação é sempre client-side: a URL muda (compartilhável), a tela não recarrega.
2. **Movimento com propósito**, com tokens de duração e curva definidos em `docs/design.md`:
   - hover: 120 ms · painéis: 280 ms · mudanças no mapa (cor, zoom): 600 ms;
   - cores do mapa interpoladas em OKLab (sem "piscar"); números fazem contagem animada;
   - troca de painel via View Transitions API, com fallback para `<Transition>` do Vue;
   - `prefers-reduced-motion` reduz tudo a fades curtos.
3. **Tema escuro único** (sem tema claro na fase 1). Paleta de dados validada para CVD e contraste
   contra a superfície escura com o validador da skill `dataviz`.
4. **Carregamento sem tela vazia**: skeletons em vez de spinners, e pré-carregamento dos anos vizinhos.

## Alternativas consideradas
- **Páginas tradicionais** (cada rota substitui a tela): perde o contexto do mapa e é justamente o que se quer evitar.
- **Tema claro + escuro**: dobra o trabalho de validação de cores. Pode entrar depois, com um ADR próprio.

## Consequências
- O layout fica mais complexo: um gerenciador de painéis e foco de teclado nos overlays (acessibilidade).
- Toda nova tela é desenhada como painel, nunca como página cheia.
