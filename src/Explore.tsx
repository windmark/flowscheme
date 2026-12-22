import { useEffect, useRef } from 'react'
import { facetLabels, shortLabels, type Collection, type Entry, type Facet } from './collections'
import type { Diagram } from './diagram/schema'
import { newParts, places, swapGroups, type Swap } from './explore'
import { Fingerprint } from './Fingerprint'
import type { Selection } from './flow'
import { useTr } from './i18n'

/** What a person tries out: where they started, and each setup they saw since. */
export type Trial = { start: { entry: Entry; doc: Diagram }; trail: Entry[] }
/** The open question, and the setup on screen when it opened. All its choices start from that setup, so a second try does not build on the first. */
export type Question = { f: Facet; from: Entry }

const Sliders = () => (
  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" aria-hidden="true">
    <path d="M4 7h9M17 7h3M4 17h3M11 17h9" />
    <circle cx="15" cy="7" r="2" />
    <circle cx="9" cy="17" r="2" />
  </svg>
)

/** The setup in one line, with the button that changes it. For a phone. */
export function SystemLine({ c, e, open, onChange }: { c: Collection; e: Entry; open: boolean; onChange: () => void }) {
  const t = useTr()
  return (
    <div className="system-line">
      <span>{places(c).map((f) => shortLabels(f, e).map(t).join(' + ')).join('\u00a0· ')}</span>
      <button aria-expanded={open} onClick={onChange}>
        <Sliders />
        {t('change')}
      </button>
    </div>
  )
}

type Props = {
  c: Collection
  e: Entry
  doc: Diagram
  trial?: Trial
  question?: Question
  ask: (q: Question | undefined) => void
  onPick: (e: Entry) => void
  onUndo: () => void
  /** Without it, there is nothing to finish. */
  onDone?: () => void
  onCompare: () => void
  select: (s: Selection) => void
}

/** Four questions, one for each place of a setup. The diagram changes with each answer. */
export function Builder({ c, e, doc, trial, question, ask, onPick, onUndo, onDone, onCompare, select }: Props) {
  const t = useTr()
  const openRow = useRef<HTMLDivElement>(null)
  const key = question?.f.key
  useEffect(() => {
    // The open question moves to the top, so its choices are in view.
    if (key) openRow.current?.scrollIntoView({ block: 'start' })
  }, [key])
  const answer = (f: Facet, x: Entry) => facetLabels(f, x).map(t).join(' + ')
  const option = (f: Facet, { entry, also }: Swap) => {
    const on = entry === e
    return (
      <button key={entry.id} className={`option${on ? ' on' : ''}`} aria-pressed={on} onClick={() => !on && onPick(entry)}>
        <Fingerprint c={c} e={entry} only={f.slot} />
        <span className="option-text">
          <span>{answer(f, entry)}</span>
          {f.slot === 'middle' && entry.guide && <small>{t(entry.guide.upside)}</small>}
          {also.length > 0 && (
            <small className="also">
              {t('alsoChanges')} {also.map((x) => answer(x, entry)).join(', ')}
            </small>
          )}
        </span>
        {on && <span aria-hidden="true">✓</span>}
      </button>
    )
  }
  const choices = ({ f, from }: Question) => {
    const g = swapGroups(c, from, f)
    return (
      <div className="options">
        {[g.from, ...g.only].map((s) => option(f, s))}
        {g.more.length > 0 && <h4>{t('changesMore')}</h4>}
        {g.more.map((s) => option(f, s))}
      </div>
    )
  }
  const added = trial ? newParts(trial.start.doc, doc) : []
  const gone = trial ? newParts(doc, trial.start.doc) : []
  return (
    <section className="builder" aria-label={t('yourSystem')}>
      <div className="builder-top">
        <div className="builder-head">
          <h2>{t('yourSystem')}</h2>
          {trial && <button onClick={onUndo}>{t('undo')}</button>}
          {onDone && (
            <button className="on" onClick={onDone}>
              {t('done')}
            </button>
          )}
        </div>
        {trial && (
          <div className="builder-change" aria-live="polite">
            {added.length > 0 && (
              <span>
                <b>{t('added')}</b>{' '}
                {added.map((n, i) => (
                  <span key={n.id}>
                    {i > 0 && ', '}
                    <button className="part" onClick={() => select({ kind: 'node', id: n.id })}>
                      {t(n.data.label)}
                    </button>
                  </span>
                ))}
              </span>
            )}
            {gone.length > 0 && (
              <span>
                <b>{t('gone')}</b> {gone.map((n) => t(n.data.label)).join(', ')}
              </span>
            )}
            {!added.length && !gone.length && <span>{t('sameParts')}</span>}
            <button className="link" onClick={onCompare}>
              {t('compareBefore')}
            </button>
          </div>
        )}
      </div>
      {places(c).map((f) => {
        const open = question?.f === f
        return (
          <div key={f.key} ref={open ? openRow : undefined} className="question">
            <button aria-expanded={open} onClick={() => ask(open ? undefined : { f, from: e })}>
              <Fingerprint c={c} e={e} only={f.slot} />
              <span className="option-text">
                <small>{t(f.question ?? f.label)}</small>
                <span>{answer(f, e)}</span>
              </span>
              <span className="chevron" aria-hidden="true">
                ⌄
              </span>
            </button>
            {open && choices(question)}
          </div>
        )
      })}
    </section>
  )
}
