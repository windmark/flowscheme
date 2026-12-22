import type { Entry } from './collections'
import { useTr } from './i18n'

/** Whether an entry suits a house, what it is based on and who checked it. */
export function EntryInfo({ e }: { e: Entry }) {
  const t = useTr()
  const g = e.guide
  if (!g) return null
  const list = (title: string, items: typeof g.fitsWhen, cls: string) => (
    <section className={cls}>
      <h3>{title}</h3>
      <ul>
        {items.map((x, i) => (
          <li key={i}>{t(x)}</li>
        ))}
      </ul>
    </section>
  )
  return (
    <div className="entry-info">
      <p className="tags">
        <span>{t(g.prevalence)}</span>
        <span className={g.status}>{t(g.status)}</span>
      </p>
      <dl>
        <dt>{t('upside')}</dt>
        <dd>{t(g.upside)}</dd>
        <dt>{t('downside')}</dt>
        <dd>{t(g.downside)}</dd>
      </dl>
      {list(t('fitsWhen'), g.fitsWhen, 'fits')}
      {list(t('avoidWhen'), g.avoidWhen, 'avoid')}
      <h3>{t('sources')}</h3>
      <ul>
        {g.sources.map((s) => (
          <li key={s.url + s.ref}>
            <a href={s.url} target="_blank" rel="noreferrer">
              {s.title}
            </a>
            {s.ref && `, ${s.ref}`}
            {s.drawing && ` (${t('drawing')})`}
          </li>
        ))}
      </ul>
      <p className="hint">{g.status === 'verified' ? `${t('verifiedBy')} ${g.verifiedBy}, ${g.verifiedOn}` : t(g.status === 'checked' ? 'checkedNote' : 'draftNote')}</p>
    </div>
  )
}
