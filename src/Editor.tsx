import { useContext } from 'react'
import { PIPE_KINDS, SYMBOL_IDS, type Diagram, type SymbolId, type Text } from './diagram/schema'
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
        <div className="row">
          <button onClick={addFitting}>{t('addFitting')}</button>
          <button onClick={() => setEdge({ points: [] })}>{t('removeBends')}</button>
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

export function SymbolSheet({ onPick, onClose }: { onPick: (s: SymbolId) => void; onClose: () => void }) {
  const t = useTr()
  return (
    <div className="sheet">
      <div className="sheet-grid">
        {SYMBOL_IDS.map((id) => {
          const def = SYMBOLS[id]
          return (
            <button key={id} onClick={() => onPick(id)}>
              <svg className="sym-icon" viewBox={`-2 -2 ${def.w + 4} ${def.h + 4}`}>
                {def.draw(def.w, def.h)}
              </svg>
              {t(def.name)}
            </button>
          )
        })}
      </div>
      <button onClick={onClose}>{t('close')}</button>
    </div>
  )
}
