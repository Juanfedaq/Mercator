// Testes de interface (e2e/). Servem o build estático com o recorte fixo de dados de e2e/fixtures/data.
// Pré-requisito: `pnpm build`. Rodar: `pnpm e2e`. Ver docs/operations.md, "Testes de interface".
import { defineConfig, devices } from '@playwright/test'

const CI = !!process.env.CI

export default defineConfig({
  testDir: 'e2e',
  fullyParallel: true,
  forbidOnly: CI,
  retries: CI ? 1 : 0,
  reporter: CI ? [['github'], ['list']] : 'list',
  use: {
    baseURL: 'http://127.0.0.1:4173/mercator/',
    // localmente usa o Chrome instalado (não baixa navegador); no CI, o Chromium do Playwright
    ...(CI ? {} : { channel: 'chrome' }),
    // o site detecta o idioma do navegador na raiz; fixa o padrão (pt) para os testes
    locale: 'pt-BR',
    trace: 'retain-on-failure',
  },
  projects: [
    { name: 'desktop', use: { viewport: { width: 1440, height: 860 } } },
    {
      name: 'mobile',
      use: { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 3, userAgent: devices['Pixel 7'].userAgent },
    },
  ],
  webServer: { command: 'node e2e/serve.mjs', url: 'http://127.0.0.1:4173/mercator/', reuseExistingServer: !CI },
})
