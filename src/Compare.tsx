import { compareNames, type Collection, type Entry } from './collections'
import { differences, type Merged } from './diagram/merge'
import type { Selection } from './flow'
import { useTr } from './i18n'
import { describe } from './Panel'

export const LETTERS = 'ABC'
/** The most layouts that one comparison shows. */
export const MAX_COMPARE = 3

export const letters = (ins: number[]) => ins.map((i) => LETTERS[i]).join('')

/** Letters for each part and pipe that only some layouts have. */
export const badgesOf = (m: Merged, layouts: number) =>
  Object.fromEntries(Object.entries(m.members).flatMap(([id, ins]) => (ins.length < layouts ? [[id, letters(ins)]] : [])))

/** Ids that belong to one layout, for the focus of the view. */
export const layoutIds = (m: Merged, k: number) => new Set(Object.entries(m.members).flatMap(([id, ins]) => (ins.includes(k) ? [id] : [])))

/** The layouts of a comparison and the list of what differs. A tap on an item selects it. */
export function CompareInfo({ c, merged, entries, select }: { c: Collection; merged: Merged; entries: Entry[]; select: (s: Selection) => void }) {
  const t = useTr()
  const name = (id: string): string => {
    const n = merged.doc.nodes.find((x) => x.id === id)
    if (n) return t(describe(merged.doc, { kind: 'node', id })?.title)
    const e = merged.doc.edges.find((x) => x.id === id)!
    return `${name(e.source)} → ${name(e.target)}`
  }
  const names = compareNames(c, entries).map(t)
  const groups = differences(merged, entries.length)
  return (
    <div className="compare-info">
      <ul className="layouts">
        {entries.map((e, i) => (
          <li key={e.id}>
            <b className="letter">{LETTERS[i]}</b> {t(e.title)}
          </li>
        ))}
      </ul>
      <h3>{t('whatDiffers')}</h3>
      {groups.length ? (
        groups.map((g) => (
          <section key={g.in.join()}>
            <h4>
              {t('onlyIn')} {g.in.map((i) => names[i]).join(` ${t('and')} `)}
            </h4>
            <div className="chips">
              {g.nodes.map((id) => (
                <button key={id} onClick={() => select({ kind: 'node', id })}>
                  {name(id)}
                </button>
              ))}
              {g.edges.map((id) => (
                <button key={id} className="pipe-chip" onClick={() => select({ kind: 'edge', id })}>
                  {name(id)}
                </button>
              ))}
            </div>
          </section>
        ))
      ) : (
        <p className="hint">{t('noDifferences')}</p>
      )}
    </div>
  )
}
