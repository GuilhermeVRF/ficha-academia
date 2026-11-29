/** Light or dark palette, chosen in Ajustes; "system" follows the device setting. */
export type ThemePreference = 'system' | 'light' | 'dark'

export const THEME_KEY = 'theme'
export const THEME_OPTIONS: { key: ThemePreference; label: string }[] = [
  { key: 'system', label: 'Sistema' },
  { key: 'light', label: 'Claro' },
  { key: 'dark', label: 'Escuro' },
]

const systemLight = window.matchMedia('(prefers-color-scheme: light)')
let current: ThemePreference = 'system'

// index.html sets the same attribute before the first paint; this keeps it in sync afterwards.
systemLight.addEventListener('change', () => {
  if (current === 'system') applyTheme(current)
})

export function applyTheme(preference: ThemePreference) {
  current = preference
  const light = preference === 'light' || (preference === 'system' && systemLight.matches)
  document.documentElement.dataset.theme = light ? 'light' : 'dark'
  // Browser chrome (status bar on Android) follows the page background.
  const background = getComputedStyle(document.documentElement).getPropertyValue('--c-bg').trim()
  for (const meta of document.querySelectorAll<HTMLMetaElement>('meta[name="theme-color"]')) meta.content = background
}
