import { useState } from 'react'
import { useTr } from './i18n'

const KEY = 'flowscheme.theme' // index.html reads it too
const THEMES = [
  { id: '', name: 'themeAuto' },
  { id: 'light', name: 'themeLight' },
  { id: 'dark', name: 'themeDark' },
] as const

function apply(id: string) {
  document.documentElement.dataset.theme = id
  localStorage.setItem(KEY, id)
}

/** Light, dark, or the system setting. All colours use light-dark(), so the colour scheme is the only switch.
 * The build replaces light-dark() for older browsers and reads the scheme from the CSS rules only. Thus an attribute sets it, not an inline style. */
export function ThemeSwitch() {
  const t = useTr()
  const [theme, setTheme] = useState(document.documentElement.dataset.theme ?? '')
  return (
    // The menu stays open, so a person sees the result and can change it back.
    <span className="segmented" role="group" aria-label={t('theme')} onClick={(e) => e.stopPropagation()}>
      {THEMES.map(({ id, name }) => (
        <button key={id} className={theme === id ? 'on' : ''} aria-pressed={theme === id} onClick={() => (apply(id), setTheme(id))}>
          {t(name)}
        </button>
      ))}
    </span>
  )
}
