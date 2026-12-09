// Copia as fronteiras (Natural Earth via world-atlas) para public/geo/. Gerado: não versionar.
import { copyFileSync, mkdirSync } from 'node:fs'
import { createRequire } from 'node:module'
const require = createRequire(import.meta.url)
const src = require.resolve('world-atlas/countries-50m.json')
mkdirSync(new URL('../public/geo/', import.meta.url), { recursive: true })
copyFileSync(src, new URL('../public/geo/countries-50m.json', import.meta.url))
console.log('geo: countries-50m.json → public/geo/')
