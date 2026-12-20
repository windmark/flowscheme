import { Background, ConnectionMode, Controls, ReactFlow, type OnEdgesChange, type OnNodesChange, type ReactFlowInstance } from '@xyflow/react'
import { useEffect, useMemo, useRef, useState } from 'react'
import { Diagram, type SymbolId } from './diagram/schema'
import { EditPanel, SymbolSheet, uid } from './Editor'
import example from './examples/heat-pump.json'
import { ArrowDefs, ComponentNode, PipeEdge, ViewContext, type FsEdge, type FsNode, type Selection } from './flow'
import { History, snapshot } from './history'
import { initialLang, LangContext, tr, UI, type Lang } from './i18n'
import { Panel } from './Panel'

const nodeTypes = { component: ComponentNode }
const edgeTypes = { pipe: PipeEdge }
const STORAGE_KEY = 'flowscheme.diagram'
const EMPTY: Diagram = { version: 1, title: {}, modes: [], nodes: [], edges: [] }

function loadSaved(): Diagram {
  try {
    const saved = Diagram.safeParse(JSON.parse(localStorage.getItem(STORAGE_KEY) ?? 'null'))
    if (saved.success) return saved.data
  } catch {
    // Unreadable storage falls back to the example.
  }
  return Diagram.parse(example)
}

export default function App() {
  const [doc, setDoc] = useState(loadSaved)
  const [lang, setLang] = useState<Lang>(initialLang)
  const [sel, select] = useState<Selection>(null)
  const [mode, setMode] = useState<string | null>(null)
  const [editing, setEditing] = useState(false)
  const [adding, setAdding] = useState(false)
  const [rf, setRf] = useState<ReactFlowInstance<FsNode, FsEdge>>()
  const history = useRef<History>(null)
  const fileInput = useRef<HTMLInputElement>(null)
  const t = (k: keyof typeof UI) => tr(UI[k], lang)

  useEffect(() => {
    document.documentElement.lang = lang
  }, [lang])

  // Save each change, and record it for undo once the user pauses.
  useEffect(() => {
    const s = snapshot(doc)
    localStorage.setItem(STORAGE_KEY, s)
    history.current ??= new History(s)
    const timer = setTimeout(() => history.current!.push(s), 400)
    return () => clearTimeout(timer)
  }, [doc])

  const restore = (s: string | undefined) => s && setDoc(JSON.parse(s))
  const replace = (d: Diagram) => {
    if (!confirm(t('confirmReplace'))) return
    setDoc(d)
    select(null)
    setMode(null)
    setTimeout(() => rf?.fitView())
  }

  const importFile = async (file: File) => {
    let data: unknown
    try {
      data = JSON.parse(await file.text())
    } catch (e) {
      return alert(`${t('invalidFile')} ${e}`)
    }
    const r = Diagram.safeParse(data)
    if (r.success) replace(r.data)
    else alert(`${t('invalidFile')} ${r.error.issues[0].message}`)
  }

  const exportFile = () => {
    const blob = new Blob([JSON.stringify(Diagram.parse(JSON.parse(snapshot(doc))), null, 2)], { type: 'application/json' })
    const a = document.createElement('a')
    a.href = URL.createObjectURL(blob)
    a.download = `${tr(doc.title, lang).replace(/[^\p{L}\p{N}]+/gu, '-') || 'diagram'}.json`
    a.click()
    URL.revokeObjectURL(a.href)
  }

  const addNode = (symbol: SymbolId) => {
    const c = document.querySelector('.canvas')!.getBoundingClientRect()
    const p = rf!.screenToFlowPosition({ x: c.x + c.width / 2, y: c.y + c.height / 2 })
    const id = uid(symbol)
    setDoc((d) => ({ ...d, nodes: [...d.nodes, { id, type: 'component', position: p, data: { symbol, label: {}, explanation: {} } }] }))
    select({ kind: 'node', id })
    setAdding(false)
  }

  const deleteSelected = () => {
    if (sel?.kind === 'node') rf?.deleteElements({ nodes: [{ id: sel.id }] })
    if (sel?.kind === 'edge') rf?.deleteElements({ edges: [{ id: sel.id }] })
    if (sel?.kind === 'marker')
      setDoc((d) => ({
        ...d,
        edges: d.edges.map((e) => (e.id === sel.edgeId ? { ...e, data: { ...e.data, markers: e.data.markers.filter((m) => m.id !== sel.id) } } : e)),
      }))
    select(null)
  }

  // Frames sit behind all other symbols.
  const nodes = useMemo(() => doc.nodes.map((n) => (n.data.symbol === 'frame' ? { ...n, zIndex: -1 } : n)), [doc.nodes])
  const onNodesChange: OnNodesChange<FsNode> = (changes) =>
    setDoc((d) => ({ ...d, nodes: changes.applyTo(d.nodes as FsNode[]) as Diagram['nodes'] }))
  const onEdgesChange: OnEdgesChange<FsEdge> = (changes) =>
    setDoc((d) => ({ ...d, edges: changes.applyTo(d.edges as FsEdge[]) as Diagram['edges'] }))

  return (
    <LangContext value={lang}>
      <ViewContext value={{ sel, select, mode, editing, update: setDoc }}>
        <div className={`app${editing ? ' is-editing' : ''}`}>
          <header className="bar">
            <h1>{tr(doc.title, lang) || t('untitled')}</h1>
            <button className={editing ? 'on' : ''} onClick={() => (setEditing(!editing), setAdding(false))}>
              {editing ? t('done') : t('edit')}
            </button>
            <button onClick={() => setLang(lang === 'de' ? 'en' : 'de')}>{lang === 'de' ? 'EN' : 'DE'}</button>
            <details className="menu">
              <summary aria-label="Menu">⋯</summary>
              <div onClick={(e) => (e.currentTarget.parentElement as HTMLDetailsElement).removeAttribute('open')}>
                <button onClick={() => replace(EMPTY)}>{t('newDiagram')}</button>
                <button onClick={() => replace(Diagram.parse(example))}>{t('loadExample')}</button>
                <button onClick={() => fileInput.current?.click()}>{t('importJson')}</button>
                <button onClick={exportFile}>{t('exportJson')}</button>
              </div>
            </details>
            <input
              ref={fileInput}
              type="file"
              accept=".json,application/json"
              hidden
              onChange={(e) => (e.target.files?.[0] && importFile(e.target.files[0]), (e.target.value = ''))}
            />
          </header>
          {editing && (
            <nav className="tools">
              <button onClick={() => setAdding(true)}>{t('add')}</button>
              <button onClick={() => restore(history.current?.undo())}>{t('undo')}</button>
              <button onClick={() => restore(history.current?.redo())}>{t('redo')}</button>
              <button disabled={!sel} onClick={deleteSelected}>
                {t('delete')}
              </button>
            </nav>
          )}
          {doc.modes.length > 0 && (
            <nav className="modes">
              <button className={mode === null ? 'on' : ''} onClick={() => setMode(null)}>
                {t('all')}
              </button>
              {doc.modes.map((m) => (
                <button key={m.id} className={mode === m.id ? 'on' : ''} onClick={() => setMode(m.id)}>
                  {tr(m.name, lang)}
                </button>
              ))}
            </nav>
          )}
          <div className="body">
            <main className="canvas">
              <ArrowDefs />
              <ReactFlow
                nodes={nodes}
                edges={doc.edges}
                nodeTypes={nodeTypes}
                edgeTypes={edgeTypes}
                onInit={setRf}
                onNodesChange={onNodesChange}
                onEdgesChange={onEdgesChange}
                onConnect={(c) => {
                  const id = uid('pipe')
                  const data = { kind: 'flow' as const, modes: [], points: [], label: {}, explanation: {}, markers: [] }
                  setDoc((d) => ({ ...d, edges: [...d.edges, { ...c, id, type: 'pipe', data }] }))
                  select({ kind: 'edge', id })
                }}
                onNodeClick={(ev, n) => {
                  // A tap on a port draws a pipe and keeps that pipe selected.
                  if (!(ev.target as Element).closest('.react-flow__handle')) select({ kind: 'node', id: n.id })
                }}
                onEdgeClick={(ev, e) => {
                  // A tap on a fitting also reaches the pipe below it.
                  if (!(ev.target as Element).closest('.fitting')) select({ kind: 'edge', id: e.id })
                }}
                onPaneClick={() => select(null)}
                connectionMode={ConnectionMode.Loose}
                nodesDraggable={editing}
                nodesConnectable={editing}
                deleteKeyCode={editing ? ['Backspace', 'Delete'] : null}
                snapToGrid={editing}
                snapGrid={[5, 5]}
                minZoom={0.2}
                fitView
              >
                <Background />
                <Controls showInteractive={false} />
              </ReactFlow>
              {adding && <SymbolSheet onPick={addNode} onClose={() => setAdding(false)} />}
            </main>
            {editing ? (
              <EditPanel doc={doc} sel={sel} update={setDoc} select={select} />
            ) : (
              <Panel doc={doc} sel={sel} mode={doc.modes.find((m) => m.id === mode)} />
            )}
          </div>
        </div>
      </ViewContext>
    </LangContext>
  )
}
