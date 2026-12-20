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

type Props = { doc: Diagram; sel: Selection; mode?: Diagram['modes'][number]; notice?: string }

export function Panel({ doc, sel, mode, notice }: Props) {
  const t = useTr()
  const d = describe(doc, sel) ?? (mode && { title: mode.name, text: mode.description })
  return (
    <aside className="panel">
      {notice && <p className="notice">{notice}</p>}
      {d ? (
        <>
          <h2>{t(d.title)}</h2>
          <p>{t(d.text)}</p>
        </>
      ) : (
        <p className="hint">{t('hint')}</p>
      )}
      <p className="disclaimer">{t('disclaimer')}</p>
    </aside>
  )
}
