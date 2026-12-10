import { expect, test, type Page } from '@playwright/test'

const BRA = 'path.country[data-key="076"]'

// Falha o teste se a página lançar erro ou logar erro no console.
function watchErrors(page: Page) {
  const errors: string[] = []
  page.on('pageerror', (e) => errors.push(e.message))
  page.on('console', (m) => m.type() === 'error' && errors.push(m.text()))
  return errors
}

async function viewBoxWidth(page: Page) {
  const vb = await page.locator('.map > svg').first().getAttribute('viewBox')
  return Number(vb!.split(' ')[2])
}

test('mapa carrega com coroplético e sem erros', async ({ page }) => {
  const errors = watchErrors(page)
  await page.goto('./')
  await expect(page.locator('path.country')).toHaveCount(241)
  await expect(page.locator('.map.ready')).toBeVisible()
  // café: o Brasil exporta, então tem cor de dado
  await expect(page.locator(BRA)).toHaveAttribute('style', /fill/)
  expect(errors).toEqual([])
})

test('clicar num país abre o painel com arcos para os parceiros', async ({ page, isMobile }) => {
  await page.goto('./')
  await expect(page.locator('.map.ready')).toBeVisible()
  if (isMobile) await page.locator(BRA).tap()
  else await page.locator(BRA).click()
  await expect(page).toHaveURL(/\/country\/BRA/)
  await expect(page.locator('aside.panel')).toBeVisible()
  await expect(page.locator('aside.panel h2, aside.panel h1').first()).toContainText('Brasil')
  await expect(page.locator('.arcs path.arc')).not.toHaveCount(0)
  await expect(page.locator(BRA)).toHaveClass(/is-selected/)
})

test('arrastar move o mapa sem selecionar; roda dá zoom; ⟲ volta', async ({ page, isMobile }) => {
  test.skip(isMobile, 'roda e botões de zoom são do desktop')
  await page.goto('./')
  await expect(page.locator('.map.ready')).toBeVisible()
  const w0 = await viewBoxWidth(page)

  await page.mouse.move(720, 430)
  await page.mouse.wheel(0, -600)
  await expect.poll(() => viewBoxWidth(page)).toBeLessThan(w0 * 0.8)

  const box = (await page.locator(BRA).boundingBox())!
  await page.mouse.move(box.x + box.width / 2, box.y + box.height / 2)
  await page.mouse.down()
  await page.mouse.move(box.x + box.width / 2 + 120, box.y + box.height / 2 + 40, { steps: 8 })
  await page.mouse.up()
  await expect(page).not.toHaveURL(/country/)

  await page.getByRole('button', { name: 'Voltar ao enquadramento' }).click()
  await expect.poll(() => viewBoxWidth(page)).toBeGreaterThan(w0 * 0.95)
})

test('camada de produção mostra o cartão com a fonte', async ({ page }) => {
  await page.goto('./?layer=production')
  await expect(page.getByRole('radio', { name: 'Produção' })).toHaveAttribute('aria-checked', 'true')
  await expect(page.locator('.map.ready')).toBeVisible()
  await expect(page.locator('a[href*="fao.org"], a[href*="usgs.gov"]').first()).toBeAttached()
})

test('camada de preços vira painel; filtros vão para a URL; o mapa não seleciona', async ({ page }) => {
  await page.goto('./')
  await page.getByRole('radio', { name: 'Preços' }).click()
  const dash = page.getByRole('region', { name: 'Painel de preços' })
  await expect(dash).toBeVisible()
  await expect(dash.locator('.tile')).not.toHaveCount(0)
  await expect(page.locator('.dock')).toBeHidden()
  await dash.getByRole('button', { name: '1 ano' }).click()
  await expect(page).toHaveURL(/range=1y/)
  await page.locator(BRA).click({ force: true })
  await expect(page).not.toHaveURL(/country/)
})

test('busca (/) leva ao país', async ({ page, isMobile }) => {
  test.skip(isMobile, 'atalho de teclado')
  await page.goto('./')
  await expect(page.locator('.map.ready')).toBeVisible()
  await page.keyboard.press('/')
  const dialog = page.getByRole('dialog', { name: 'Buscar produto ou país' })
  await expect(dialog).toBeVisible()
  await page.keyboard.type('Colômbia')
  await page.keyboard.press('Enter')
  await expect(page).toHaveURL(/\/country\/COL/)
})

test('inglês em /en', async ({ page }) => {
  await page.goto('./en')
  await expect(page.getByRole('radio', { name: 'Trade' })).toBeVisible()
  await expect(page.locator('html')).toHaveAttribute('lang', /en/)
})

test('celular: dock e barra cabem na tela', async ({ page, isMobile }) => {
  test.skip(!isMobile, 'layout do celular')
  await page.goto('./')
  await expect(page.locator('.map.ready')).toBeVisible()
  const vw = page.viewportSize()!.width
  for (const sel of ['.dock', 'header.bar', '.dock .years button']) {
    const b = (await page.locator(sel).last().boundingBox())!
    expect(b.x, sel).toBeGreaterThanOrEqual(0)
    expect(b.x + b.width, sel).toBeLessThanOrEqual(vw + 0.5)
  }
  // o conteúdo da barra cabe dentro dela (não só dentro da tela)
  const bar = (await page.locator('header.bar').boundingBox())!
  for (const sel of ['header.bar .langs', 'header.bar .layers']) {
    const b = (await page.locator(sel).boundingBox())!
    expect(b.x + b.width, sel).toBeLessThanOrEqual(bar.x + bar.width + 0.5)
  }
  await expect(page.locator('header.bar .langs a:visible')).toHaveText(['EN'])
})

test.describe('navegador em inglês', () => {
  test.use({ locale: 'en-US' })
  test('a raiz redireciona para /en sem erro de hidratação', async ({ page }) => {
    const errors = watchErrors(page)
    await page.goto('./')
    await expect(page).toHaveURL(/\/en\/?$/)
    await expect(page.getByRole('radio', { name: 'Trade' })).toBeVisible()
    await expect(page.locator('.map.ready')).toBeVisible()
    expect(errors).toEqual([])
  })

  test('a escolha salva (cookie pt) vence o idioma do navegador', async ({ page, context }) => {
    await context.addCookies([{ name: 'mercator_lang', value: 'pt', url: 'http://127.0.0.1:4173/' }])
    await page.goto('./')
    await expect(page.getByRole('radio', { name: 'Comércio' })).toBeVisible()
    await expect(page).not.toHaveURL(/\/en/)
  })
})

test('país que não reportou aparece estimado (derivado), hachurado e com fonte dos parceiros', async ({ page }) => {
  await page.goto('./country/RUS?hs=0901&year=2023')
  await expect(page.locator('.hatches path')).not.toHaveCount(0)
  const panel = page.locator('aside.panel')
  await expect(panel.getByText('Derivado').first()).toBeVisible()
  await expect(panel.getByText(/Rússia não reportou ao Comtrade em 2023/).first()).toBeVisible()
  // "verificar" do valor estimado filtra os dados dos parceiros pelo país como parceiro (M49 643)
  await expect(panel.locator('a.verify').first()).toHaveAttribute('href', /partnerCode=643/)
})

test('perfil do país: total, capítulos, parceiros; o fluxo muda pela URL', async ({ page }) => {
  await page.goto('./country/BRA?hs=0901&year=2023')
  const prof = page.getByRole('region', { name: 'Comércio total' })
  await expect(prof).toBeVisible()
  await expect(prof.locator('.rows').first().locator('li')).not.toHaveCount(0)
  await expect(prof.getByText('Combustíveis minerais', { exact: false }).first()).toBeAttached()
  await expect(prof.locator('a.verify').first()).toHaveAttribute('href', /reporterCode=76/)
  await prof.getByRole('radio', { name: 'Importações' }).click()
  await expect(page).toHaveURL(/flow=m/)
})

test('sem perfil publicado (404 ou HTML no lugar do JSON), a seção não aparece', async ({ page }) => {
  await page.route('**/data/profile/**', (r) =>
    r.fulfill({ status: 200, contentType: 'text/html', body: '<!DOCTYPE html><html></html>' }),
  )
  await page.goto('./country/BRA?hs=0901&year=2023')
  await expect(page.locator('aside.panel')).toBeVisible()
  await expect(page.getByText('Exportações').first()).toBeVisible()
  await expect(page.locator('section.profile')).toHaveCount(0)
})
