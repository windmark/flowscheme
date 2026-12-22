import { useState, type CSSProperties } from 'react'
import { facetLabels, type Collection, type Entry, type Facet } from './collections'
import type { Diagram } from './diagram/schema'
import { newParts, places, swaps, type Swap } from './explore'
import { Fingerprint } from './Fingerprint'
import type { Selection } from './flow'
import { useTr } from './i18n'

/** The places of an entry. A tap on one opens its choices. */
export function Places({ c, e, open, onOpen }: { c: Collection; e: Entry; open?: Facet; onOpen: (f: Facet) => void }) {
  const t = useTr()
  return (
    <nav className="places" aria-label={t('explore')}>
      {places(c).map((f) => (
        <button key={f.key} aria-haspopup="dialog" aria-expanded={open === f} onClick={() => onOpen(f)}>
          <Fingerprint c={c} e={e} only={f.slot} />
          <span>
            <small>{t(f.label)}</small>
            <b>{facetLabels(f, e).map(t).join(' + ')}</b>
          </span>
        </button>
      ))}
    </nav>
  )
}

/** All choices for one place. A choice that changes other places says so before the tap. */
export function SwapSheet({ c, e, f, onPick, onClose }: { c: Collection; e: Entry; f: Facet; onPick: (e: Entry) => void; onClose: () => void }) {
  const t = useTr()
  const [far, setFar] = useState(false)
  const all = swaps(c, e, f)
  const text = (x: Facet, to: Entry) => facetLabels(x, to).map(t).join(' + ')
  const item = ({ entry, also }: Swap) => (
    <button key={entry.id} className={`swap${entry === e ? ' current' : ''}`} aria-current={entry === e} onClick={() => (entry === e ? onClose() : onPick(entry))}>
      <Fingerprint c={c} e={entry} only={f.slot} />
      <span className="card-text">
        <span className="card-title">{text(f, entry)}</span>
        {also.map((x) => (
          <span key={x.key} className="card-sub">
            {t(x.label)}: <s>{text(x, e)}</s> → {text(x, entry)}
          </span>
        ))}
      </span>
      {entry === e ? <span className="card-freq common">{t('now')}</span> : entry.guide && <span className={`card-freq ${entry.guide.prevalence}`}>{t(entry.guide.prevalence)}</span>}
    </button>
  )
  const groups = [
    { title: t('fitsAsIs'), list: all.filter((s) => !s.also.length) },
    { title: t('changesMore'), list: all.filter((s) => s.also.length && !s.far) },
  ]
  const rest = all.filter((s) => s.far)
  const farTitle = `${t('alsoChanges')} ${t(c.facets[0].label)}`
  return (
    <div className="scrim" onClick={(ev) => ev.target === ev.currentTarget && onClose()} onKeyDown={(ev) => ev.key === 'Escape' && onClose()}>
      <div className="filter-sheet swaps" style={{ '--place': places(c).indexOf(f) } as CSSProperties} role="dialog" aria-label={t(f.label)}>
        <div className="row-between">
          <h2>{t(f.label)}</h2>
          <button autoFocus onClick={onClose}>
            {t('close')}
          </button>
        </div>
        {groups.map((g) => g.list.length > 0 && (
          <section key={g.title}>
            <h3 className="section-title">{g.title}</h3>
            {g.list.map(item)}
          </section>
        ))}
        {rest.length > 0 && (
          <section>
            {far ? (
              <>
                <h3 className="section-title">{farTitle}</h3>
                {rest.map(item)}
              </>
            ) : (
              <button onClick={() => setFar(true)}>
                {farTitle} ({rest.length})
              </button>
            )}
          </section>
        )}
      </div>
    </div>
  )
}

export type Before = { entry: Entry; doc: Diagram }

/** What the last choice added and removed. */
export function ChangeInfo({ before, doc, select, onUndo, onCompare }: { before: Before; doc: Diagram; select: (s: Selection) => void; onUndo: () => void; onCompare: () => void }) {
  const t = useTr()
  const added = newParts(before.doc, doc)
  const gone = newParts(doc, before.doc)
  return (
    <div className="notice change">
      {added.length > 0 && (
        <div className="chips">
          <b>{t('added')}</b>
          {added.map((n) => (
            <button key={n.id} onClick={() => select({ kind: 'node', id: n.id })}>
              {t(n.data.label)}
            </button>
          ))}
        </div>
      )}
      {gone.length > 0 && (
        <div>
          <b>{t('gone')}</b> {gone.map((n) => t(n.data.label)).join(', ')}
        </div>
      )}
      {!added.length && !gone.length && <div>{t('sameParts')}</div>}
      <span className="row">
        <button onClick={onUndo}>{t('undo')}</button>
        <button onClick={onCompare}>{t('compareBefore')}</button>
      </span>
    </div>
  )
}
