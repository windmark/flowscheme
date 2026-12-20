import { useContext, useState } from 'react'
import { PIPE_KINDS, SYMBOL_IDS, type Diagram, type Step, type SymbolId, type Text } from './diagram/schema'
import { updateEdge, type Selection } from './flow'
import { LangContext, UI, useTr } from './i18n'
import { SYMBOLS } from './symbols'

export const uid = (prefix: string) => `${prefix}-${Math.random().toString(36).slice(2, 7)}`

function TextField({ label, value, onChange, long }: { label: string; value: Text; onChange: (t: Text) => void; long?: boolean }) {
  const lang = useContext(LangContext)
  const props = {
    value: value[lang] ?? '',
    placeholder: value[lang === 'de' ? 'en' : 'de'],
    onChange: (e: { target: { value: string } }) => onChange({ ...value, [lang]: e.target.value }),
  }
  return (
    <label className="field">
      {label}
      {long ? <textarea rows={4} {...props} /> : <input {...props} />}
    </label>
  )
}

function TagField({ tags, onChange }: { tags: string[]; onChange: (tags: string[]) => void }) {
  const t = useTr()
  const [draft, setDraft] = useState('')
  const add = () => {
    const tag = draft.trim()
    if (tag && !tags.includes(tag)) onChange([...tags, tag])
    setDraft('')
  }
  return (
    <div className="field">
      <label htmlFor="tag-input">{t('tags')}</label>
      {tags.length > 0 && (
        <div className="chips">
          {tags.map((tag) => (
            <button key={tag} className="on" aria-label={`${t('removeTag')}: ${tag}`} onClick={() => onChange(tags.filter((x) => x !== tag))}>
              {tag} ×
            </button>
          ))}
        </div>
      )}
      <input
        id="tag-input"
        value={draft}
        placeholder={t('addTag')}
        enterKeyHint="done"
        onChange={(e) => setDraft(e.target.value.replace(',', ''))}
        onKeyDown={(e) => (e.key === 'Enter' || e.key === ',') && (e.preventDefault(), add())}
        onBlur={add}
      />
    </div>
  )
}

type Props = { doc: Diagram; sel: Selection; update: (f: (d: Diagram) => Diagram) => void; select: (s: Selection) => void }

export function EditPanel({ doc, sel, update, select }: Props) {
  const t = useTr()
  const node = sel?.kind === 'node' ? doc.nodes.find((n) => n.id === sel.id) : undefined
  const edge = sel ? doc.edges.find((e) => e.id === (sel.kind === 'marker' ? sel.edgeId : sel.id)) : undefined
  const marker = sel?.kind === 'marker' ? edge?.data.markers.find((m) => m.id === sel.id) : undefined

  const setNode = (data: Partial<Diagram['nodes'][number]['data']>) =>
    update((d) => ({ ...d, nodes: d.nodes.map((n) => (n.id === node!.id ? { ...n, data: { ...n.data, ...data } } : n)) }))
  const setEdge = (data: Partial<Diagram['edges'][number]['data']>) =>
    update(updateEdge(edge!.id, (e) => ({ ...e, data: { ...e.data, ...data } })))
  const setMarker = (m: Partial<NonNullable<typeof marker>>) =>
    setEdge({ markers: edge!.data.markers.map((x) => (x.id === marker!.id ? { ...x, ...m } : x)) })

  const addFitting = () => {
    const used = doc.edges.flatMap((e) => e.data.markers.map((m) => Number(m.label) || 0))
    const m = { id: uid('m'), t: 0.5, label: String(Math.max(0, ...used) + 1), name: {}, explanation: {} }
    setEdge({ markers: [...edge!.data.markers, m] })
    select({ kind: 'marker', id: m.id, edgeId: edge!.id })
  }

  let body
  if (node) {
    body = (
      <>
        <h2>{t(SYMBOLS[node.data.symbol].name)}</h2>
        <TextField label={t('label')} value={node.data.label} onChange={(label) => setNode({ label })} />
        <TextField label={t('detail')} value={node.data.detail} onChange={(detail) => setNode({ detail })} />
        <TextField label={t('explanation')} value={node.data.explanation} onChange={(explanation) => setNode({ explanation })} long />
      </>
    )
  } else if (marker) {
    body = (
      <>
        <label className="field">
          {t('number')}
          <input value={marker.label} maxLength={4} onChange={(e) => setMarker({ label: e.target.value })} />
        </label>
        <TextField label={t('name')} value={marker.name} onChange={(name) => setMarker({ name })} />
        <TextField label={t('explanation')} value={marker.explanation} onChange={(explanation) => setMarker({ explanation })} long />
        <label className="field">
          {t('position')}
          <input type="range" min={0} max={1} step={0.01} value={marker.t} onChange={(e) => setMarker({ t: Number(e.target.value) })} />
        </label>
        <button onClick={() => (setEdge({ markers: edge!.data.markers.filter((m) => m.id !== marker.id) }), select(null))}>{t('delete')}</button>
      </>
    )
  } else if (edge) {
    const toggle = (id: string) =>
      setEdge({ modes: edge.data.modes.includes(id) ? edge.data.modes.filter((m) => m !== id) : [...edge.data.modes, id] })
    body = (
      <>
        <label className="field">
          {t('pipeKind')}
          <select value={edge.data.kind} onChange={(e) => setEdge({ kind: e.target.value as (typeof PIPE_KINDS)[number] })}>
            {PIPE_KINDS.map((k) => (
              <option key={k} value={k}>
                {t(UI[`kind_${k}`])}
              </option>
            ))}
          </select>
        </label>
        {doc.modes.length > 0 && (
          <fieldset className="field">
            <legend>{t('activeIn')}</legend>
            {doc.modes.map((m) => (
              <label key={m.id} className="check">
                <input type="checkbox" checked={edge.data.modes.includes(m.id)} onChange={() => toggle(m.id)} /> {t(m.name)}
              </label>
            ))}
          </fieldset>
        )}
        <TextField label={t('label')} value={edge.data.label} onChange={(label) => setEdge({ label })} />
        <TextField label={t('explanation')} value={edge.data.explanation} onChange={(explanation) => setEdge({ explanation })} long />
        <label className="check">
          <input type="checkbox" checked={edge.data.route === 'auto'} onChange={(e) => setEdge({ route: e.target.checked ? 'auto' : undefined, points: [] })} />{' '}
          {t('autoRoute')}
        </label>
        <div className="row">
          <button onClick={addFitting}>{t('addFitting')}</button>
          {edge.data.route !== 'auto' && <button onClick={() => setEdge({ points: [] })}>{t('removeBends')}</button>}
        </div>
      </>
    )
  } else {
    const setModes = (f: (m: Diagram['modes']) => Diagram['modes']) => update((d) => ({ ...d, modes: f(d.modes) }))
    const removeMode = (id: string) =>
      update((d) => ({
        ...d,
        modes: d.modes.filter((m) => m.id !== id),
        edges: d.edges.map((e) => ({ ...e, data: { ...e.data, modes: e.data.modes.filter((m) => m !== id) } })),
      }))
    body = (
      <>
        <p className="hint">{t('editHint')}</p>
        <TextField label={t('title')} value={doc.title} onChange={(title) => update((d) => ({ ...d, title }))} />
        <TagField tags={doc.tags} onChange={(tags) => update((d) => ({ ...d, tags }))} />
        <h3>{t('modes')}</h3>
        {doc.modes.map((m) => (
          <div key={m.id} className="mode-edit">
            <TextField label={t('name')} value={m.name} onChange={(name) => setModes((ms) => ms.map((x) => (x.id === m.id ? { ...x, name } : x)))} />
            <TextField
              label={t('description')}
              value={m.description}
              onChange={(description) => setModes((ms) => ms.map((x) => (x.id === m.id ? { ...x, description } : x)))}
              long
            />
            <button onClick={() => removeMode(m.id)}>{t('delete')}</button>
          </div>
        ))}
        <button onClick={() => setModes((ms) => [...ms, { id: uid('mode'), name: UI.newMode, description: {} }])}>{t('addMode')}</button>
        <Walkthrough doc={doc} update={update} />
      </>
    )
  }

  return (
    <aside className="panel editing">
      {body}
      <p className="disclaimer">{t('textLang')}</p>
    </aside>
  )
}

function Walkthrough({ doc, update }: Pick<Props, 'doc' | 'update'>) {
  const t = useTr()
  const parts = doc.nodes.filter((n) => n.data.symbol !== 'frame')
  const setSteps = (f: (s: Step[]) => Step[]) => update((d) => ({ ...d, walkthrough: f(d.walkthrough) }))
  const setStep = (i: number, p: Partial<Step>) => setSteps((ss) => ss.map((x, j) => (j === i ? { ...x, ...p } : x)))
  return (
    <>
      <h3>{t('walkthrough')}</h3>
      {doc.walkthrough.map((step, i) => (
        <div key={i} className="mode-edit">
          <TextField label={`${t('step')} ${i + 1}`} value={step.text} onChange={(text) => setStep(i, { text })} long />
          <label className="field">
            {t('modes')}
            <select value={step.mode ?? ''} onChange={(e) => setStep(i, { mode: e.target.value || undefined })}>
              <option value="">{t('noMode')}</option>
              {doc.modes.map((m) => (
                <option key={m.id} value={m.id}>
                  {t(m.name)}
                </option>
              ))}
            </select>
          </label>
          <fieldset className="field">
            <legend>{t('highlight')}</legend>
            <div className="chips">
              {parts.map((n) => {
                const on = step.focus.includes(n.id)
                return (
                  <button
                    key={n.id}
                    className={on ? 'on' : ''}
                    aria-pressed={on}
                    onClick={() => setStep(i, { focus: on ? step.focus.filter((f) => f !== n.id) : [...step.focus, n.id] })}
                  >
                    {t(n.data.label) || t(SYMBOLS[n.data.symbol].name)}
                  </button>
                )
              })}
            </div>
          </fieldset>
          <div className="row">
            {i > 0 && <button onClick={() => setSteps((ss) => [...ss.slice(0, i - 1), ss[i], ss[i - 1], ...ss.slice(i + 1)])}>{t('moveUp')}</button>}
            <button onClick={() => setSteps((ss) => ss.filter((_, j) => j !== i))}>{t('delete')}</button>
          </div>
        </div>
      ))}
      <button onClick={() => setSteps((ss) => [...ss, { text: {}, focus: [] }])}>{t('addStep')}</button>
    </>
  )
}

export function SymbolSheet({ onPick, onClose }: { onPick: (s: SymbolId) => void; onClose: () => void }) {
  const t = useTr()
  return (
    <div className="sheet">
      <div className="sheet-grid">
        {SYMBOL_IDS.map((id) => {
          return (
            <button key={id} onClick={() => onPick(id)}>
              {t(SYMBOLS[id].name)}
            </button>
          )
        })}
      </div>
      <button onClick={onClose}>{t('close')}</button>
    </div>
  )
}
