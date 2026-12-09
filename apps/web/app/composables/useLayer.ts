export type Layer = 'trade' | 'production' | 'prices'
export const LAYERS: Layer[] = ['trade', 'production', 'prices']

/** Camada ativa, guardada na URL (?layer=) para que toda visão seja compartilhável. */
export function useLayer() {
  const route = useRoute()
  const router = useRouter()
  return computed<Layer>({
    get: () => (LAYERS.includes(route.query.layer as Layer) ? (route.query.layer as Layer) : 'trade'),
    set: (layer) => {
      router.replace({ query: { ...route.query, layer: layer === 'trade' ? undefined : layer } })
    },
  })
}
