// Decisões: docs/decisions/0004 (estático em /mercator), 0006 (i18n), 0008 (app de tela única + motion).
export default defineNuxtConfig({
  compatibilityDate: '2026-12-01',
  devtools: { enabled: true },

  modules: ['@nuxtjs/i18n', '@nuxt/fonts'],

  css: ['~/assets/css/tokens.css', '~/assets/css/base.css'],

  app: {
    baseURL: '/mercator/',
    // Painéis entram/saem sobre o mapa; o mapa vive no layout e nunca desmonta.
    pageTransition: { name: 'panel', mode: 'out-in' },
    head: {
      htmlAttrs: { style: 'color-scheme: dark' },
      meta: [
        { name: 'theme-color', content: '#0a0d13' },
        { name: 'color-scheme', content: 'dark' },
      ],
      link: [{ rel: 'icon', type: 'image/svg+xml', href: '/mercator/favicon.svg' }],
      // Idioma na raiz ANTES da hidratação. O HTML da raiz é o pré-renderizado em pt; se o i18n trocar para
      // en durante a hidratação, o Vue acusa divergência e o texto pisca. Mesma regra do detectBrowserLanguage
      // abaixo: cookie da escolha do usuário, senão o primeiro idioma do navegador que o site tem.
      script: [
        {
          tagPriority: 'critical',
          innerHTML:
            "(function(){var p=location.pathname;if(p!=='/mercator/'&&p!=='/mercator/index.html')return;" +
            "var m=document.cookie.match(/(?:^|; )mercator_lang=(pt|en)/),l=m&&m[1];" +
            "if(!l){var ls=navigator.languages||[navigator.language];for(var i=0;i<ls.length;i++){var c=String(ls[i]).slice(0,2).toLowerCase();if(c==='pt'||c==='en'){l=c;break}}}" +
            "if(l==='en')location.replace('/mercator/en'+location.search+location.hash)})()",
        },
      ],
    },
  },

  i18n: {
    defaultLocale: 'pt',
    strategy: 'prefix_except_default',
    locales: [
      { code: 'pt', language: 'pt-BR', name: 'Português', file: 'pt.json' },
      { code: 'en', language: 'en', name: 'English', file: 'en.json' },
    ],
    detectBrowserLanguage: { useCookie: true, cookieKey: 'mercator_lang', redirectOn: 'root' },
  },

  fonts: {
    families: [
      { name: 'Inter', provider: 'google', weights: [400, 500, 600, 700] },
      { name: 'JetBrains Mono', provider: 'google', weights: [400, 500] },
    ],
  },

  nitro: {
    prerender: { routes: ['/', '/en', '/methodology', '/en/methodology'], crawlLinks: true },
  },

  typescript: { strict: true },
})
