import { useState } from 'react'
import { useTr } from './i18n'
import { Choice } from './Menu'

const KEY = 'flowscheme.theme' // index.html reads it too

function apply(id: string) {
  document.documentElement.dataset.theme = id
  localStorage.setItem(KEY, id)
}

/** Light, dark, or the system setting. All colours use light-dark(), so the colour scheme is the only switch.
 * The build replaces light-dark() for older browsers and reads the scheme from the CSS rules only. Thus an attribute sets it, not an inline style. */
export function ThemeSwitch() {
  const t = useTr()
  const [theme, setTheme] = useState(document.documentElement.dataset.theme ?? '')
  const options: [string, string][] = [['', t('themeAuto')], ['light', t('themeLight')], ['dark', t('themeDark')]]
  return <Choice label={t('theme')} value={theme} options={options} onPick={(id) => (apply(id), setTheme(id))} />
}
