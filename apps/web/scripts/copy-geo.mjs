// Gera as fronteiras (Natural Earth 1:50m via world-atlas) em public/geo/. Gerado: não versionar.
// Simplificação (topojson-simplify, área esférica) mantém ~35% dos pontos: invisível na escala do mapa-múndi e
// reduz muito o custo de pintura do SVG (hover, troca de ano). Ver docs/design.md, "Desempenho do mapa".
import { mkdirSync, writeFileSync } from 'node:fs'
import { createRequire } from 'node:module'
import { quantize } from 'topojson-client'
import { presimplify, quantile, simplify } from 'topojson-simplify'

const KEEP = 0.35 // fração aproximada de pontos mantidos
const require = createRequire(import.meta.url)
const topo = require('world-atlas/countries-50m.json')
const pre = presimplify(topo)
const simple = simplify(pre, quantile(pre, KEEP))
// tira o peso (3ª coordenada) e quantiza de novo: arquivo compacto como o original
simple.arcs = simple.arcs.map((arc) => arc.map(([x, y]) => [x, y]))
const out = quantize(simple, 1e5)
mkdirSync(new URL('../public/geo/', import.meta.url), { recursive: true })
writeFileSync(new URL('../public/geo/countries-50m.json', import.meta.url), JSON.stringify(out))
const pts = (t) => t.arcs.reduce((a, x) => a + x.length, 0)
console.log(`geo: countries-50m.json → public/geo/ (${pts(out)} pontos, ${Math.round(JSON.stringify(out).length / 1024)} KB)`)
