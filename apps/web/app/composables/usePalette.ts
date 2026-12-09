/** Estado da paleta de busca (produtos e países). Aberta pelo dock, pela barra ou por "/" e Ctrl/⌘+K. */
export function usePalette() {
  const open = useState('palette-open', () => false)
  return { open, show: () => (open.value = true), hide: () => (open.value = false) }
}
