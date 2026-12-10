// Servidor estático dos testes de interface: serve o build (apps/web/.output/public) em /mercator/,
// mas /mercator/data/* vem de e2e/fixtures/data (recorte fixo e versionado). Rotas sem arquivo caem
// no 200.html (SPA), como o .htaccess faz na Hostinger.
import { createServer } from 'node:http'
import { readFile, stat } from 'node:fs/promises'
import { extname, join, normalize } from 'node:path'
import { fileURLToPath } from 'node:url'

const root = fileURLToPath(new URL('..', import.meta.url))
const site = join(root, 'apps/web/.output/public')
const fixtures = join(root, 'e2e/fixtures/data')
const port = Number(process.env.PORT ?? 4173)
const BASE = '/mercator/'
const TYPES = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css',
  '.json': 'application/json', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.png': 'image/png',
}

async function file(path) {
  try {
    const s = await stat(path)
    if (s.isDirectory()) return file(join(path, 'index.html'))
    return { body: await readFile(path), type: TYPES[extname(path)] ?? 'application/octet-stream' }
  } catch {
    return null
  }
}

createServer(async (req, res) => {
  const url = decodeURIComponent(new URL(req.url, 'http://x').pathname)
  if (!url.startsWith(BASE)) {
    res.writeHead(302, { location: BASE }).end()
    return
  }
  const rel = normalize(url.slice(BASE.length)).replace(/^(\.\.[/\\])+/, '')
  const found = rel.startsWith('data/')
    ? await file(join(fixtures, rel.slice(5)))
    : (await file(join(site, rel))) ?? (extname(rel) ? null : await file(join(site, '200.html')))
  if (!found) {
    res.writeHead(404).end('not found')
    return
  }
  res.writeHead(200, { 'content-type': found.type, 'cache-control': 'no-store' }).end(found.body)
}).listen(port, '127.0.0.1', () => console.log(`e2e: http://127.0.0.1:${port}${BASE}`))
