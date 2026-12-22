import type { ReactNode } from 'react'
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
}

export function Panel({ doc, sel, mode, notice, tour, children, legend, curated }: Props) {
  const t = useTr()
  const d = describe(doc, sel) ?? (mode && { title: mode.name, text: mode.description })
  return (
    <aside className="panel">
      {notice && <div className="notice">{notice}</div>}
      {tour ? (
        <>
          <p className="hint">
            {t('step')} {tour.step + 1} {t('of')} {doc.walkthrough.length}
          </p>
          <p>{t(doc.walkthrough[tour.step].text)}</p>
          <div className="row">
            <button disabled={tour.step === 0} onClick={() => tour.goTo(tour.step - 1)}>
              {t('back')}
            </button>
            {tour.step < doc.walkthrough.length - 1 ? (
              <button className="on" onClick={() => tour.goTo(tour.step + 1)}>
                {t('next')}
              </button>
            ) : (
              <button className="on" onClick={() => tour.goTo(null)}>
                {t('finish')}
              </button>
            )}
          </div>
        </>
      ) : d ? (
        <>
          <h2>{t(d.title)}</h2>
          <p>{t(d.text)}</p>
        </>
      ) : (
        <>
          {!(curated && notice) && <p className="hint">{t(curated ? 'exploreHint' : 'hint')}</p>}
          {!children && doc.tags.length > 0 && (
            <p className="tags">
              {doc.tags.map((tag) => (
                <span key={tag}>{tag}</span>
              ))}
            </p>
          )}
        </>
      )}
      {!d && !tour && legend}
      {children}
      <p className="disclaimer">{t(curated ? 'advice' : 'disclaimer')}</p>
    </aside>
  )
}
