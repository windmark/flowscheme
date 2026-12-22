import type { ReactNode } from 'react'
import { useTr } from './i18n'

const ICONS = {
  compare: 'M4 5h6v14H4zM14 5h6v14h-6z',
  layout: 'M4 5h16v6H4zM4 13h16v6H4z',
  edit: 'M4 20l1-4L16 5l3 3L8 19zM14 7l3 3',
  share: 'M12 15V4M8 7.500l4-4 4 4M6 11H5v9h14v-9h-1',
  image: 'M4 5h16v14H4zM4 16l5-5 4 4 2-2 5 4M15 9v.01',
  save: 'M12 4v11M8 11.500l4 4 4-4M5 20h14',
  open: 'M4 6h6l2 3h8v10H4z',
  add: 'M12 5v14M5 12h14',
  example: 'M6 4h12v16l-6-4-6 4z',
  load: 'M12 20V9M8 12.500l4-4 4 4M5 4h14',
}

/** One action in the menu. It is a tile with a short label, or a row in a list. */
export function MenuItem({ icon, label, onClick }: { icon: keyof typeof ICONS; label: string; onClick: () => void }) {
  return (
    <button onClick={onClick}>
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.800" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
        <path d={ICONS[icon]} />
      </svg>
      {label}
    </button>
  )
}

/** The ⋯ menu. A tap on an action closes it. So does a tap outside, which hits the backdrop of the summary (see app.css). */
export function Menu({ children }: { children: ReactNode }) {
  const t = useTr()
  return (
    <details className="menu" onKeyDown={(e) => e.key === 'Escape' && e.currentTarget.open && (e.preventDefault(), e.currentTarget.removeAttribute('open'))}>
      <summary aria-label={t('menu')}>⋯</summary>
      <div className="menu-box" onClick={(e) => (e.target as Element).closest('button') && e.currentTarget.parentElement!.removeAttribute('open')}>
        {children}
      </div>
    </details>
  )
}

/** A setting in the menu. The menu stays open, so a person sees the result and can change it back. */
export function Choice({ label, value, options, onPick }: { label: string; value: string; options: [id: string, name: string][]; onPick: (id: string) => void }) {
  return (
    <div className="segmented" role="group" aria-label={label} onClick={(e) => e.stopPropagation()}>
      {options.map(([id, name]) => (
        <button key={id} className={value === id ? 'on' : ''} aria-pressed={value === id} onClick={() => onPick(id)}>
          {name}
        </button>
      ))}
    </div>
  )
}
