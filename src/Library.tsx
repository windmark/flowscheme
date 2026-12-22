import { Suspense, use, useEffect, useState } from 'react'
import { COLLECTIONS, facetIcons, facetLabels, filterEntries, groupEntries, loadDiagram, type Collection, type Entry, type Filters } from './collections'
import type { Diagram } from './diagram/schema'
import { THUMB_H, THUMB_W, thumbPaths } from './diagram/thumb'
import { EntryInfo } from './EntryInfo'
import { Fingerprint } from './Fingerprint'
import { useTr } from './i18n'
import { MAX_COMPARE } from './Compare'

const KINDS = ['flow', 'return', 'dhw', 'cold', 'circulation', 'refrigerant', 'other'] as const

function ThumbSvg({ doc, className = 'thumb' }: { doc: Diagram; className?: string }) {
  const t = thumbPaths(doc)
  return (
    <svg className={className} viewBox={`0 0 ${THUMB_W} ${THUMB_H}`} aria-hidden="true">
      <path d={t.frames} className="t-frame" />
      {KINDS.map((k) => t.pipes[k] && <path key={k} d={t.pipes[k]} className="t-pipe" style={{ stroke: `var(--${k})` }} />)}
      <path d={t.boxes} className="t-box" />
      <path d={t.accent} className="t-accent" />
    </svg>
  )
}

function EntryThumbInner({ c, e, className }: { c: Collection; e: Entry; className?: string }) {
  return <ThumbSvg doc={use(loadDiagram(c, e))} className={className} />
}

/** Preview of a collection entry. It loads the diagram file the first time. */
function EntryThumb(props: { c: Collection; e: Entry; className?: string }) {
  return (
    <Suspense fallback={<span className={props.className ?? 'thumb'} />}>
      <EntryThumbInner {...props} />
    </Suspense>
  )
}

/** The four-place picture of an entry, or a preview of its diagram if the collection has no icons. */
function EntryPicture({ c, e }: { c: Collection; e: Entry }) {
  return Object.keys(facetIcons(c, e)).length ? <Fingerprint c={c} e={e} /> : <EntryThumb c={c} e={e} />
}

const ChevronLeft = () => (
  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" aria-hidden="true">
    <path d="M15 6l-6 6 6 6" />
  </svg>
)
const SearchIcon = () => (
  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" aria-hidden="true">
    <circle cx="11" cy="11" r="7" />
    <path d="M20 20l-3.5-3.5" />
  </svg>
)

type Props = {
  mine: Diagram
  onOpenMine: () => void
  onOpen: (c: Collection, list: Entry[], i: number) => void
  onClose: () => void
  onCompare: (c: Collection, entries: Entry[]) => void
  /** The open collection, or none for the first page of the library. */
  shelf?: Collection
  onShelf: (c: Collection | undefined) => void
  /** Opens the library in this collection, with these entries picked for a comparison. */
  pick?: { c: Collection; entries: Entry[] }
}

/** The library: all collections, the diagram saved on this device, and each collection with search and filters. */
export function Library({ mine, onOpenMine, onOpen, onClose, onCompare, pick, shelf: c, onShelf }: Props) {
  const t = useTr()
  const [query, setQuery] = useState('')
  const [filters, setFilters] = useState<Filters>({})
  const [sheet, setSheet] = useState(false)
  useEffect(() => {
    if (!sheet) return
    const close = (e: KeyboardEvent) => e.key === 'Escape' && (e.preventDefault(), setSheet(false))
    addEventListener('keydown', close, true)
    return () => removeEventListener('keydown', close, true)
  }, [sheet])
  const [picked, setPicked] = useState<string | null>(null)
  // Diagrams picked for a comparison, in the order of the tabs.
  const [compare, setCompare] = useState<Entry[]>(pick?.entries ?? [])

  const openCollection = (col?: Collection) => {
    onShelf(col)
    setFilters({})
    setPicked(null)
    setCompare([])
  }
  const toggleCompare = (e: Entry) =>
    setCompare((cs) => (cs.includes(e) ? cs.filter((x) => x !== e) : cs.length < MAX_COMPARE ? [...cs, e] : cs))

  if (!c) {
    const q = query.trim().toLowerCase()
    const mineMatches = !q || [mine.title.en, mine.title.de, ...mine.tags].join(' ').toLowerCase().includes(q)
    const hits = q ? COLLECTIONS.flatMap((col) => filterEntries(col, q, {}).map((e) => ({ col, e }))) : []
    return (
      <div className="library">
        <header className="bar">
          <h1>{t('library')}</h1>
          <button onClick={onClose}>{t('close')}</button>
        </header>
        <div className="lib-scroll">
          <label className="search">
            <SearchIcon />
            <input value={query} onChange={(e) => setQuery(e.target.value)} placeholder={t('searchAll')} aria-label={t('searchAll')} />
          </label>
          {q ? (
            <section>
              {hits.map(({ col, e }) => (
                <button key={col.id + e.id} className="card" onClick={() => onOpen(col, [e], 0)}>
                  <EntryPicture c={col} e={e} />
                  <span className="card-text">
                    <span className="eyebrow">{t(col.title)}</span>
                    <span className="card-title">{t(e.title)}</span>
                  </span>
                </button>
              ))}
              {mineMatches && <MineCard mine={mine} onOpenMine={onOpenMine} />}
              {!hits.length && !mineMatches && <p className="hint">{t('noMatch')}</p>}
            </section>
          ) : (
            <>
              <section>
                <h2 className="section-title">{t('collections')}</h2>
                {COLLECTIONS.map((col) => {
                  const n = col.entries.length
                  const covers = [col.entries[0], col.entries[Math.floor(n / 2)], col.entries[n - 1]].filter(Boolean)
                  return (
                    <button key={col.id} className="card collection" onClick={() => openCollection(col)}>
                      <span className="covers">
                        {covers.map((e) => (
                          <EntryThumb key={e.id} c={col} e={e} />
                        ))}
                      </span>
                      <span className="card-title">{t(col.title)}</span>
                      <span className="card-sub">
                        {n} {t('diagrams')} · {t(col.description)}
                      </span>
                    </button>
                  )
                })}
              </section>
              <section>
                <h2 className="section-title">{t('onThisDevice')}</h2>
                <MineCard mine={mine} onOpenMine={onOpenMine} />
              </section>
            </>
          )}
        </div>
      </div>
    )
  }

  const [first, ...rest] = c.facets
  const groups = groupEntries(c, filterEntries(c, query, filters))
  const list = groups.flatMap((g) => g.entries)
  const active = rest.filter((f) => filters[f.key]).length
  const sel = list.find((e) => e.id === picked) ?? list[0]
  const setFilter = (key: string, v: string | undefined) => setFilters((fs) => ({ ...fs, [key]: v }))
  const clear = () => (setFilters({}), setQuery(''))
  // Someone who came to compare picks with a tap on the whole row.
  // On a wide screen a tap shows the preview beside the list. On a phone it opens the diagram.
  const tap = (e: Entry, i: number) =>
    pick && compare.length ? toggleCompare(e) : matchMedia('(min-width: 900px)').matches ? setPicked(e.id) : onOpen(c, list, i)

  return (
    <div className="library">
      <header className="bar">
        <button className="icon" aria-label={t('back')} onClick={() => openCollection()}>
          <ChevronLeft />
        </button>
        <h1>
          {t(c.title)}
          <small>{t('collectionReadOnly')}</small>
        </h1>
        <button onClick={onClose}>{t('close')}</button>
      </header>
      <div className="lib-split">
        <div className="lib-list">
          <div className="lib-controls">
            <label className="search">
              <SearchIcon />
              <input value={query} onChange={(e) => setQuery(e.target.value)} placeholder={t('searchCollection')} aria-label={t('searchCollection')} />
            </label>
            {first && (
              <div className="chip-row">
                <button className={!filters[first.key] ? 'on' : ''} aria-pressed={!filters[first.key]} onClick={() => setFilter(first.key, undefined)}>
                  {t('all')}
                </button>
                {Object.entries(first.values).map(([v, label]) => (
                  <button key={v} className={filters[first.key] === v ? 'on' : ''} aria-pressed={filters[first.key] === v} onClick={() => setFilter(first.key, v)}>
                    {t(label)}
                  </button>
                ))}
              </div>
            )}
            <div className="row-between">
              {rest.length > 0 && (
                <button className={active ? 'on' : ''} onClick={() => setSheet(true)}>
                  {t('filters')}
                  {active ? ` · ${active}` : ''}
                </button>
              )}
              <span className="count">
                {list.length === c.entries.length ? `${list.length} ${t('diagrams')}` : `${list.length} ${t('of')} ${c.entries.length} ${t('diagrams')}`}
              </span>
            </div>
          </div>
          <div className="lib-scroll">
            {groups.map((g, gi) => (
              <section key={gi}>
                {g.label && (
                  <h2 className="section-title">
                    {t(g.label)} <span className="count">{g.entries.length}</span>
                  </h2>
                )}
                {g.entries.map((e) => {
                  const k = compare.indexOf(e)
                  const i = list.indexOf(e)
                  return (
                    <div key={e.id} className="card-row">
                      <button className={`card${sel?.id === e.id ? ' picked' : ''}`} onClick={() => tap(e, i)} onDoubleClick={() => !compare.length && onOpen(c, list, i)}>
                        <EntryPicture c={c} e={e} />
                        <span className="card-text">
                          <span className="card-title">{t(e.name ?? e.title)}</span>
                          <span className="card-sub">{rest.filter((f) => !e.name || f.slot !== 'middle').map((f) => facetLabels(f, e).map(t).join(' + ')).join(' · ')}</span>
                          {e.guide && <span className={`card-freq ${e.guide.prevalence}`}>{t(e.guide.prevalence)}</span>}
                        </span>
                      </button>
                      <button
                        className={`pick${k >= 0 ? ' on' : ''}`}
                        aria-pressed={k >= 0}
                        aria-label={`${t('compare')}: ${t(e.name ?? e.title)}`}
                        title={t(k >= 0 ? 'inCompare' : compare.length >= MAX_COMPARE ? 'compareFull' : 'compare')}
                        disabled={k < 0 && compare.length >= MAX_COMPARE}
                        onClick={() => toggleCompare(e)}
                      >
                        {k >= 0 ? '✓' : '+'}
                      </button>
                    </div>
                  )
                })}
              </section>
            ))}
            {!list.length && (
              <div className="empty">
                <p>{t('noMatch')}</p>
                <button onClick={clear}>{t('clearAll')}</button>
              </div>
            )}
          </div>
        </div>
        {sel && (
          <aside className="lib-preview">
            <EntryThumb key={sel.id} c={c} e={sel} className="thumb big" />
            <div className="preview-head">
              <div>
                {first && <div className="eyebrow">{facetLabels(first, sel).map(t).join(', ')}</div>}
                <h2>{t(sel.title)}</h2>
                <p>{t(sel.summary)}</p>
              </div>
              <div className="preview-actions">
                <button className="on" onClick={() => onOpen(c, list, list.indexOf(sel))}>
                  {t('open')}
                </button>
              </div>
            </div>
            <dl className="facts">
              {c.facets.map((f) => (
                <div key={f.key}>
                  <dt>{t(f.label)}</dt>
                  <dd>{facetLabels(f, sel).map(t).join(' + ')}</dd>
                </div>
              ))}
            </dl>
            <EntryInfo e={sel} />
          </aside>
        )}
      </div>
      {compare.length > 0 && (
        <div className="tray" role="region" aria-label={t('compare')}>
          <span className="tray-text">
            <b>{compare.map((e) => t(e.name ?? e.title)).join(' · ')}</b>
            {t(compare.length < 2 ? 'pickOneMore' : compare.length < MAX_COMPARE ? 'orOneMore' : 'compareFull')}
          </span>
          <button className="link" onClick={() => setCompare([])}>
            {t('clearAll')}
          </button>
          <button className="on" disabled={compare.length < 2} onClick={() => onCompare(c, compare)}>
            {t('compare')}
          </button>
        </div>
      )}
      {sheet && (
        <div className="scrim" onClick={(e) => e.target === e.currentTarget && setSheet(false)}>
          <div className="filter-sheet" role="dialog" aria-modal="true" aria-label={t('filters')}>
            <div className="row-between">
              <h2>{t('filters')}</h2>
              <button className="link" onClick={() => setFilters({})}>
                {t('clearAll')}
              </button>
            </div>
            {rest.map((f) => (
              <fieldset key={f.key}>
                <legend>{t(f.label)}</legend>
                <div className="chip-row wrap">
                  {Object.entries(f.values).map(([v, label]) => (
                    <button
                      key={v}
                      className={filters[f.key] === v ? 'on' : ''}
                      aria-pressed={filters[f.key] === v}
                      onClick={() => setFilter(f.key, filters[f.key] === v ? undefined : v)}
                    >
                      {t(label)}
                    </button>
                  ))}
                </div>
              </fieldset>
            ))}
            <button className="on wide" onClick={() => setSheet(false)}>
              {t('show')} {list.length} {t('diagrams')}
            </button>
          </div>
        </div>
      )}
    </div>
  )
}

function MineCard({ mine, onOpenMine }: { mine: Diagram; onOpenMine: () => void }) {
  const t = useTr()
  return (
    <button className="card" onClick={onOpenMine}>
      <ThumbSvg doc={mine} />
      <span className="card-text">
        <span className="card-title">{t(mine.title) || t('untitled')}</span>
        <span className="card-sub">{[t('savedHere'), ...mine.tags].join(' · ')}</span>
      </span>
    </button>
  )
}
