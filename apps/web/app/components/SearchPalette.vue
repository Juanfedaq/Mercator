<script setup lang="ts">
// Paleta de busca: sem texto, produtos agrupados; com texto, produtos (nome PT/EN ou HS) e países.
// Teclado: "/" ou Ctrl/⌘+K abre; ↑↓ navega; Enter escolhe; Esc fecha.
const { t, locale } = useI18n()
const route = useRoute()
const localePath = useLocalePath()
const countryName = useCountryName()
const { index, product, set } = useTrade()
const { open, show, hide } = usePalette()
const lang = computed(() => (locale.value === 'en' ? 'en' : 'pt'))

const q = ref('')
const input = ref<HTMLInputElement>()
const active = ref(0)

const GROUPS = ['agriculture', 'energy', 'metals', 'other'] as const
const groups = computed(() =>
  GROUPS.map((g) => ({ id: g, products: (index.value?.products ?? []).filter((p) => (p.group ?? 'other') === g) })).filter(
    (g) => g.products.length,
  ),
)

type Item = { kind: 'product'; hs: string; label: string; sub: string } | { kind: 'country'; iso3: string; label: string; sub: string }

const items = computed<Item[]>(() => {
  const term = fold(q.value.trim())
  const products: Item[] = (index.value?.products ?? [])
    .filter(
      (p) =>
        !term ||
        [p.name.pt, p.name.en, p.hs, p.official ?? '', ...Object.values(index.value?.commodities?.[p.commodity] ?? {})].some(
          (s) => fold(s).includes(term),
        ),
    )
    .map((p) => ({ kind: 'product', hs: p.hs, label: p.name[lang.value], sub: `HS ${p.hs}` }))
  if (!term) return products
  const countries: Item[] = allIso3()
    .map((iso3) => ({ iso3, name: countryName(iso3), other: regionName(iso3, lang.value === 'en' ? 'pt' : 'en') }))
    .filter((c) => c.name && (fold(c.name).includes(term) || fold(c.other).includes(term) || c.iso3.toLowerCase() === term))
    .sort((a, b) => Number(!fold(a.name).startsWith(term)) - Number(!fold(b.name).startsWith(term)) || a.name.localeCompare(b.name))
    .slice(0, 8)
    .map((c) => ({ kind: 'country', iso3: c.iso3, label: c.name, sub: c.iso3 }))
  return [...products, ...countries]
})
const productItems = computed(() => items.value.filter((i) => i.kind === 'product'))
const countryItems = computed(() => items.value.filter((i) => i.kind === 'country'))
watch(q, () => (active.value = 0))

function choose(item?: Item) {
  if (!item) return
  if (item.kind === 'product') set({ hs: item.hs })
  else navigateTo(localePath({ name: 'country-iso3', params: { iso3: item.iso3 }, query: route.query }))
  hide()
}

function onKey(e: KeyboardEvent) {
  const n = items.value.length
  if (e.key === 'ArrowDown') { e.preventDefault(); active.value = (active.value + 1) % Math.max(1, n) }
  else if (e.key === 'ArrowUp') { e.preventDefault(); active.value = (active.value - 1 + n) % Math.max(1, n) }
  else if (e.key === 'Enter') { e.preventDefault(); choose(items.value[active.value]) }
  else if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); hide() }
}
watch(active, async (i) => {
  await nextTick()
  document.querySelector(`[data-pi="${i}"]`)?.scrollIntoView({ block: 'nearest' })
})

// atalho global
function onGlobalKey(e: KeyboardEvent) {
  const tag = (e.target as HTMLElement)?.tagName
  const typing = tag === 'INPUT' || tag === 'TEXTAREA'
  if ((e.key === 'k' && (e.metaKey || e.ctrlKey)) || (e.key === '/' && !typing)) {
    e.preventDefault()
    show()
  }
}
onMounted(() => window.addEventListener('keydown', onGlobalKey))
onBeforeUnmount(() => window.removeEventListener('keydown', onGlobalKey))

watch(open, async (o) => {
  if (!o) return
  q.value = ''
  active.value = Math.max(0, items.value.findIndex((i) => i.kind === 'product' && i.hs === product.value?.hs))
  await nextTick()
  input.value?.focus()
})
const indexOf = (item: Item) => items.value.indexOf(item)
const pidx = (hs: string) => items.value.findIndex((i) => i.kind === 'product' && i.hs === hs)
</script>

<template>
  <Transition name="palette">
    <div v-if="open" class="scrim" @pointerdown.self="hide">
      <div class="palette glass" role="dialog" aria-modal="true" :aria-label="t('palette.label')" @keydown="onKey">
        <div class="field">
          <svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><circle cx="7" cy="7" r="4.5" fill="none" stroke="currentColor" stroke-width="1.5" /><path d="m10.5 10.5 3 3" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" /></svg>
          <input
            ref="input"
            v-model="q"
            type="search"
            role="combobox"
            aria-expanded="true"
            aria-controls="palette-list"
            :aria-activedescendant="`pi-${active}`"
            :placeholder="t('palette.placeholder')"
            autocomplete="off"
            spellcheck="false"
          >
          <kbd>Esc</kbd>
        </div>

        <div id="palette-list" class="list" role="listbox">
          <template v-if="!q.trim()">
            <section v-for="g in groups" :key="g.id">
              <h3>{{ t(`groups.${g.id}`) }}</h3>
              <div class="chips">
                <button
                  v-for="p in g.products"
                  :id="`pi-${pidx(p.hs)}`"
                  :key="p.hs"
                  role="option"
                  :data-pi="pidx(p.hs)"
                  :aria-selected="active === pidx(p.hs)"
                  :class="{ current: p.hs === product?.hs, hl: active === pidx(p.hs) }"
                  @click="set({ hs: p.hs }); hide()"
                  @pointerenter="active = pidx(p.hs)"
                >
                  {{ p.name[lang] }}
                </button>
              </div>
            </section>
          </template>

          <template v-else>
            <section v-if="productItems.length">
              <h3>{{ t('palette.products') }}</h3>
              <button
                v-for="it in productItems"
                :id="`pi-${indexOf(it)}`"
                :key="`p${indexOf(it)}`"
                role="option"
                class="row"
                :data-pi="indexOf(it)"
                :aria-selected="active === indexOf(it)"
                :class="{ hl: active === indexOf(it) }"
                @click="choose(it)"
                @pointerenter="active = indexOf(it)"
              >
                <span>{{ it.label }}</span><small class="mono">{{ it.sub }}</small>
              </button>
            </section>
            <section v-if="countryItems.length">
              <h3>{{ t('palette.countries') }}</h3>
              <button
                v-for="it in countryItems"
                :id="`pi-${indexOf(it)}`"
                :key="`c${indexOf(it)}`"
                role="option"
                class="row"
                :data-pi="indexOf(it)"
                :aria-selected="active === indexOf(it)"
                :class="{ hl: active === indexOf(it) }"
                @click="choose(it)"
                @pointerenter="active = indexOf(it)"
              >
                <span>{{ it.label }}</span><small class="mono">{{ it.sub }}</small>
              </button>
            </section>
            <p v-if="!items.length" class="empty">{{ t('palette.empty') }}</p>
          </template>
        </div>
        <p class="hint">{{ t('palette.hint') }}</p>
      </div>
    </div>
  </Transition>
</template>

<style scoped>
.scrim {
  position: fixed;
  inset: 0;
  z-index: 40;
  display: flex;
  justify-content: center;
  align-items: flex-start;
  padding: calc(16px + var(--bar-height) + 24px) 16px 16px;
  background: rgb(5 7 11 / 0.45);
}
.palette {
  width: min(560px, 100%);
  background: var(--surface-1); /* opaco: o cartão atrás não pode vazar pelo vidro */
  max-height: min(560px, calc(100vh - 140px));
  display: flex;
  flex-direction: column;
  border-radius: var(--radius-l);
  overflow: hidden;
}
.field { display: flex; align-items: center; gap: 10px; padding: 12px 14px; border-bottom: 1px solid var(--border); color: var(--text-muted); }
.field input {
  flex: 1;
  min-width: 0;
  border: 0;
  outline: 0;
  background: none;
  color: var(--text-primary);
  font: inherit;
  font-size: 15px;
}
.field input::-webkit-search-cancel-button { display: none; }
kbd {
  font-family: var(--font-mono);
  font-size: 10px;
  padding: 2px 6px;
  border-radius: var(--radius-s);
  color: var(--text-muted);
  box-shadow: inset 0 0 0 1px var(--border-strong);
}
.list { overflow-y: auto; padding: 6px 8px 8px; scrollbar-width: thin; }
h3 { margin: 10px 6px 6px; font-size: 11px; font-weight: 600; letter-spacing: 0.1em; text-transform: uppercase; color: var(--text-muted); }
.chips { display: flex; flex-wrap: wrap; gap: 6px; padding: 0 4px; }
.chips button {
  border: 0;
  padding: 7px 12px;
  border-radius: var(--radius-s);
  background: var(--surface-2);
  box-shadow: inset 0 0 0 1px var(--border);
  color: var(--text-secondary);
  font-size: 13px;
  cursor: pointer;
  transition: background var(--dur-fast), color var(--dur-fast), box-shadow var(--dur-fast);
}
.chips button.hl { background: var(--surface-3); color: var(--text-primary); box-shadow: inset 0 0 0 1px var(--border-strong); }
.chips button.current { color: var(--accent); background: var(--accent-soft); box-shadow: inset 0 0 0 1px rgb(240 198 116 / 0.3); }
.row {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  width: 100%;
  border: 0;
  padding: 8px 10px;
  border-radius: var(--radius-s);
  background: none;
  color: var(--text-secondary);
  font-size: 14px;
  text-align: left;
  cursor: pointer;
}
.row small { font-size: 11px; color: var(--text-muted); }
.row.hl { background: var(--surface-3); color: var(--text-primary); }
.empty { margin: 16px 8px; font-size: 13px; color: var(--text-muted); }
.hint { margin: 0; padding: 8px 14px; border-top: 1px solid var(--border); font-size: 11px; color: var(--text-muted); }

.palette-enter-active, .palette-leave-active { transition: opacity var(--dur-base) var(--ease-out); }
.palette-enter-active .palette, .palette-leave-active .palette { transition: transform var(--dur-base) var(--ease-out); }
.palette-enter-from, .palette-leave-to { opacity: 0; }
.palette-enter-from .palette, .palette-leave-to .palette { transform: translateY(-8px) scale(0.98); }

@media (max-width: 719px) {
  .scrim { padding: calc(16px + var(--bar-height) + 8px) 8px 8px; }
  .hint { display: none; }
}
</style>
