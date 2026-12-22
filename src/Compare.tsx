import { compareNames, differing, facetLabels, type Collection, type Entry } from './collections'
import { isClose, spotlight, type Merged } from './diagram/merge'
import type { Diagram, Text } from './diagram/schema'
import type { Selection } from './flow'
import { useTr } from './i18n'

/** The most setups that one comparison shows. */
export const MAX_COMPARE = 3

const nodesOf = (m: Merged, ids: string[], k: number) =>
  ids.flatMap((id) => {
    const n = m.doc.nodes.find((x) => x.id === id)
    return n ? [{ id, data: m.own[k].get(id) ?? n.data }] : []
  })
const title = (t: (x: Text) => string, d: Diagram['nodes'][number]['data'], detail = false) => t(d.label) + (detail && t(d.detail) ? ` (${t(d.detail)})` : '')

/** For the card on a phone: what this setup has or lacks, compared with the others. */
export function CompareCard({ merged, k }: { merged: Merged; k: number }) {
  const t = useTr()
  const { own, altered, missing } = spotlight(merged, k)
  if (!isClose(merged)) return <div>{t('farApart')}</div>
  const line = (label: string, text: string) =>
    text && (
      <div>
        <b>{label}</b> {text}
      </div>
    )
  const names = (ids: string[], detail = false) => nodesOf(merged, ids, k).map((n) => title(t, n.data, detail)).join(', ')
  return (
    <div className="change">
      {line(t('onlyHere'), names(own))}
      {line(t('altered'), names(altered, true))}
      {line(t('notHere'), names(missing))}
      {!own.length && !altered.length && !missing.length && <div>{t('samePartsHere')}</div>}
    </div>
  )
}

/** The comparison in words, one column for each setup. A tap on a part shows it in the diagram. */
export function CompareTable({ c, merged, entries, select }: { c: Collection; merged: Merged; entries: Entry[]; select: (k: number, s: Selection) => void }) {
  const t = useTr()
  const names = compareNames(c, entries)
  const spots = entries.map((_, k) => spotlight(merged, k))
  const list = (items: Text[]) => (
    <ul>
      {items.map((x, i) => (
        <li key={i}>{t(x)}</li>
      ))}
    </ul>
  )
  const parts = (k: number) => {
    const { own, altered } = spots[k]
    const items = [...nodesOf(merged, own, k).map((n) => ({ ...n, detail: false })), ...nodesOf(merged, altered, k).map((n) => ({ ...n, detail: true }))]
    return items.length
      ? items.map((n) => (
          <button key={n.id} className="link" onClick={() => select(k, { kind: 'node', id: n.id })}>
            {title(t, n.data, n.detail)}
          </button>
        ))
      : '–'
  }
  // The names hold only one of the places that differ. If there are more, each gets a row.
  const differ = differing(c, entries)
  const rows = [
    ...(differ.length > 1 ? differ.map((f) => ({ label: t(f.label), cell: (e: Entry) => facetLabels(f, e).map(t).join(' + ') })) : []),
    { label: t('ownParts'), cell: (_: Entry, k: number) => parts(k) },
    { label: t('upside'), cell: (e: Entry) => t(e.guide?.upside) },
    { label: t('downside'), cell: (e: Entry) => t(e.guide?.downside) },
    { label: t('fitsWhen'), cell: (e: Entry) => list(e.guide?.fitsWhen ?? []) },
    { label: t('avoidWhen'), cell: (e: Entry) => list(e.guide?.avoidWhen ?? []) },
    { label: t('prevalence'), cell: (e: Entry) => e.guide && t(e.guide.prevalence) },
    { label: t('status'), cell: (e: Entry) => e.guide && t(e.guide.status) },
  ]
  return (
    <table className="compare-table">
      <thead>
        <tr>
          {names.map((n, i) => (
            <th key={i} scope="col">
              {t(n)}
            </th>
          ))}
        </tr>
      </thead>
      {rows.map((r) => (
        <tbody key={r.label}>
          <tr>
            <th scope="rowgroup" colSpan={entries.length}>
              {r.label}
            </th>
          </tr>
          <tr>
            {entries.map((e, k) => (
              <td key={e.id}>{r.cell(e, k)}</td>
            ))}
          </tr>
        </tbody>
      ))}
    </table>
  )
}
