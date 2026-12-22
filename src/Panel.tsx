import { useEffect, useRef, type ReactNode } from 'react'
import type { Diagram, Text } from './diagram/schema'
import type { Selection } from './flow'
import { UI, useTr } from './i18n'
import { SYMBOLS } from './symbols'

const has = (t: Text) => Boolean(t.en || t.de)

/** Title and explanation of the selected element. */
export function describe(doc: Diagram, sel: Selection): { title: Text; text: Text } | undefined {
  if (!sel) return
  if (sel.kind === 'node') {
    const n = doc.nodes.find((n) => n.id === sel.id)
    return n && { title: has(n.data.label) ? n.data.label : SYMBOLS[n.data.symbol].name, text: n.data.explanation }
  }
  const e = doc.edges.find((e) => e.id === ('edgeId' in sel ? sel.edgeId : sel.id))
  if (sel.kind === 'marker') {
    const m = e?.data.markers.find((m) => m.id === sel.id)
    return m && { title: has(m.name) ? m.name : { en: m.label }, text: m.explanation }
  }
  return e && { title: has(e.data.label) ? e.data.label : UI[`kind_${e.data.kind}`], text: e.data.explanation }
}

type Props = {
  doc: Diagram
  sel: Selection
  mode?: Diagram['modes'][number]
  notice?: ReactNode
  tour?: { step: number; goTo: (i: number | null) => void }
  children?: ReactNode
  legend?: ReactNode
  /** The diagram comes from a collection. */
  curated?: boolean
  /** What a person can tap, while nothing is selected. */
  hint?: 'hint'
}

function Tour({ doc, step, goTo }: { doc: Diagram; step: number; goTo: (i: number | null) => void }) {
  const t = useTr()
  return (
    <>
      <p className="hint">
        {t('step')} {step + 1} {t('of')} {doc.walkthrough.length}
      </p>
      <p>{t(doc.walkthrough[step].text)}</p>
      <div className="row">
        <button disabled={step === 0} onClick={() => goTo(step - 1)}>
          {t('back')}
        </button>
        {step < doc.walkthrough.length - 1 ? (
          <button className="on" onClick={() => goTo(step + 1)}>
            {t('next')}
          </button>
        ) : (
          <button className="on" onClick={() => goTo(null)}>
            {t('finish')}
          </button>
        )}
      </div>
    </>
  )
}

/** On a phone: a small card over the canvas, for one thing at a time. It is as tall as its text and never makes the canvas smaller. */
export function Card({ children, onClose, onHeight, className = '' }: { children: ReactNode; /** Without it, the content has its own way to close. */ onClose?: () => void; className?: string; onHeight: (h: number) => void }) {
  const t = useTr()
  const ref = useRef<HTMLDivElement>(null)
  useEffect(() => {
    const el = ref.current!
    const size = new ResizeObserver(() => onHeight(el.offsetHeight + 16))
    size.observe(el)
    return () => {
      size.disconnect()
      onHeight(0)
    }
  }, [onHeight])
  return (
    <div ref={ref} className={`phone-card panel ${className}`} role={onClose && 'status'}>
      {onClose && (
        <button className="card-close" aria-label={t('close')} onClick={onClose}>
          ×
        </button>
      )}
      {children}
    </div>
  )
}

/** What the card or the panel says about the selection, the walkthrough or the mode. */
export function Detail({ doc, sel, mode, tour }: Pick<Props, 'doc' | 'sel' | 'mode' | 'tour'>) {
  const t = useTr()
  if (tour) return <Tour doc={doc} step={tour.step} goTo={tour.goTo} />
  const d = describe(doc, sel) ?? (mode && { title: mode.name, text: mode.description })
  return (
    d && (
      <>
        <h2>{t(d.title)}</h2>
        <p>{t(d.text)}</p>
      </>
    )
  )
}

export function Panel({ doc, sel, mode, notice, tour, children, legend, curated, hint }: Props) {
  const t = useTr()
  const detail = tour || sel || mode
  return (
    <aside className="panel">
      {notice && <div className="notice">{notice}</div>}
      <Detail doc={doc} sel={sel} mode={mode} tour={tour} />
      {!detail && (
        <>
          {hint && !(curated && notice) && <p className="hint">{t(hint)}</p>}
          {!children && doc.tags.length > 0 && (
            <p className="tags">
              {doc.tags.map((tag) => (
                <span key={tag}>{tag}</span>
              ))}
            </p>
          )}
          {legend}
        </>
      )}
      {children}
      <p className="disclaimer">{t(curated ? 'advice' : 'disclaimer')}</p>
    </aside>
  )
}
