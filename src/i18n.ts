import { createContext, useContext } from 'react'
import type { Text } from './diagram/schema'

export type Lang = 'en' | 'de'

export const LangContext = createContext<Lang>('en')

export const initialLang = (): Lang => (navigator.language.startsWith('de') ? 'de' : 'en')

export const tr = (t: Text | undefined, lang: Lang) => t?.[lang] || t?.en || t?.de || ''

export const UI = {
  hint: {
    en: 'Tap a part, pipe or fitting to read what it does.',
    de: 'Tippe auf ein Bauteil, ein Rohr oder eine Armatur, um zu lesen, was es tut.',
  },
  disclaimer: {
    en: 'A user made this diagram. Nobody checked it. It does not replace advice from an installer.',
    de: 'Ein Nutzer hat dieses Schema erstellt. Niemand hat es geprüft. Es ersetzt keine Beratung durch einen Fachbetrieb.',
  },
  all: { en: 'All', de: 'Alle' },
  untitled: { en: 'Untitled diagram', de: 'Unbenanntes Schema' },
  kind_flow: { en: 'Flow pipe', de: 'Vorlauf' },
  kind_return: { en: 'Return pipe', de: 'Rücklauf' },
  kind_dhw: { en: 'Hot water pipe', de: 'Warmwasserleitung' },
  kind_cold: { en: 'Cold water pipe', de: 'Kaltwasserleitung' },
  kind_circulation: { en: 'Circulation pipe', de: 'Zirkulationsleitung' },
  kind_refrigerant: { en: 'Refrigerant pipe', de: 'Kältemittelleitung' },
  kind_other: { en: 'Pipe', de: 'Leitung' },
} satisfies Record<string, Text>

export function useTr() {
  const lang = useContext(LangContext)
  return (t: Text | keyof typeof UI | undefined) => tr(typeof t === 'string' ? UI[t] : t, lang)
}
