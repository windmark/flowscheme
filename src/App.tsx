import { Background, ConnectionMode, Controls, ReactFlow, useNodesInitialized, useReactFlow, ViewportPortal, type OnEdgesChange, type OnNodesChange, type ReactFlowInstance } from '@xyflow/react'
import { useEffect, useMemo, useRef, useState } from 'react'
import { Diagram, PIPE_KINDS, type SymbolId } from './diagram/schema'
import { EditPanel, SymbolSheet, uid } from './Editor'
import { EXAMPLE, EXAMPLE_VERSION, isOldExample } from './examples'
import { ArrowDefs, ComponentNode, PipeEdge, ViewContext, type FsEdge, type FsNode, type Selection } from './flow'
import { focusOf, stepFocus } from './diagram/focus'
import { frameMembers, moveMembers, type Members } from './diagram/frames'
import { withAutoRoutes } from './diagram/avoid'
import { fromFragment, LinkError, toFragment } from './diagram/share'
import { exportPng, cssColor } from './exportImage'
import { History, snapshot } from './history'
import { initialLang, LangContext, tr, UI, type Lang } from './i18n'
import { describe, Panel } from './Panel'
import { loadDiagram, type Collection, type Entry } from './collections'
import { EntryInfo } from './EntryInfo'
import { Library } from './Library'
import { mergeLayouts, type Merged } from './diagram/merge'
import { badgesOf, CompareInfo, layoutIds, LETTERS } from './Compare'

const nodeTypes = { component: ComponentNode }
const edgeTypes = { pipe: PipeEdge }
const STORAGE_KEY = 'flowscheme.diagram'
// Version of the example the user last loaded or chose to skip.
const EXAMPLE_KEY = 'flowscheme.exampleVersion'
const EMPTY: Diagram = { version: 1, title: {}, modes: [], nodes: [], edges: [], walkthrough: [], tags: [] }

function loadSaved(): Diagram {
  try {
    const saved = Diagram.safeParse(JSON.parse(localStorage.getItem(STORAGE_KEY) ?? 'null'))
    if (saved.success) return saved.data
  } catch {
    // Unreadable storage falls back to the example.
  }
  localStorage.setItem(EXAMPLE_KEY, EXAMPLE_VERSION)
  return EXAMPLE
}

/** Shows the whole diagram when another one opens and when the canvas changes its size, for example because the panel grows. */
function AutoFit({ of }: { of: Diagram | null }) {
  const { fitView } = useReactFlow()
  const ready = useNodesInitialized()
  const ref = useRef<HTMLSpanElement>(null)
  useEffect(() => {
    if (!of || !ready) return
    // React Flow measures the canvas too. The next frame is after that.
    const fit = new ResizeObserver(() => requestAnimationFrame(() => fitView({ padding: '4%' })))
    fit.observe(ref.current!.closest('.canvas')!)
    return () => fit.disconnect()
  }, [of, ready, fitView])
  return <span ref={ref} hidden />
}

export default function App() {
  const [doc, setDoc] = useState(loadSaved)
  const [oldExample, setOldExample] = useState(() => isOldExample(doc, localStorage.getItem(EXAMPLE_KEY)))
  const exampleSeen = () => {
    localStorage.setItem(EXAMPLE_KEY, EXAMPLE_VERSION)
    setOldExample(false)
  }
  const [lang, setLang] = useState<Lang>(initialLang)
  const [sel, setSel] = useState<Selection>(null)
  // On a phone the panel can collapse to one line. A new selection opens it again.
  const [panelOpen, setPanelOpen] = useState(true)
  // Index of the walkthrough step on screen, or null outside the walkthrough.
  const [step, setStep] = useState<number | null>(null)
  const select = (s: Selection) => {
    setSel(s)
    setStep(null)
    if (s) setPanelOpen(true)
  }
  const [mode, setMode] = useState<string | null>(null)
  const [editing, setEditing] = useState(false)
  const [adding, setAdding] = useState(false)
  // True while the app shows a diagram from a share link. Such a diagram is not saved.
  const [shared, setShared] = useState(false)
  // The collection list a diagram was opened from, and its place in that list. Such a diagram is not saved either.
  const [browse, setBrowse] = useState<{ c: Collection; list: Entry[]; i: number } | null>(null)
  // The layouts under comparison and their merged diagram. Such a diagram is not saved either.
  const [compare, setCompare] = useState<{ c: Collection; entries: Entry[]; merged: Merged } | null>(null)
  // Index of the one layout to show in a comparison, or null for all.
  const [layout, setLayout] = useState<number | null>(null)
  const [sideBySide, setSideBySide] = useState(false)
  // The library mounts on first use and then stays, so its search and filters survive a look at a diagram.
  const [library, setLibrary] = useState<'closed' | 'open' | 'hidden'>('closed')
  const rf = useRef<ReactFlowInstance<Diagram['nodes'][number], Diagram['edges'][number]>>(null)
  const history = useRef<History>(null)
  const fileInput = useRef<HTMLInputElement>(null)
  const t = (k: keyof typeof UI) => tr(UI[k], lang)

  useEffect(() => {
    document.documentElement.lang = lang
  }, [lang])

  useEffect(() => {
    const open = () =>
      fromFragment(location.hash)
        .then((d) => {
          if (!d) return
          setDoc(d)
          setShared(true)
          setEditing(false)
          select(null)
        })
        .catch((e) =>
          alert(e instanceof LinkError && e.message !== 'broken' ? `${tr(UI.invalidLink, lang)} ${e.message}` : tr(UI.brokenLink, lang)),
        )
    open()
    addEventListener('hashchange', open)
    return () => removeEventListener('hashchange', open)
  }, []) // eslint-disable-line react-hooks/exhaustive-deps -- lang only words the error message

  // Save each change, and record it for undo once the user pauses.
  useEffect(() => {
    const s = snapshot(doc)
    if (shared || browse || compare) return
    localStorage.setItem(STORAGE_KEY, s)
    history.current ??= new History(s)
    const timer = setTimeout(() => history.current!.push(s), 400)
    return () => clearTimeout(timer)
  }, [doc, shared, browse, compare])

  const restore = (s: string | undefined) => s && setDoc(JSON.parse(s))
  const leaveShared = () => {
    setShared(false)
    setBrowse(null)
    setCompare(null)
    history.current = null
    window.history.replaceState(null, '', location.pathname)
  }
  const show = (d: Diagram) => {
    setDoc(d)
    setEditing(false)
    setStep(null)
    setSel(null)
    setMode(null)
  }
  const openEntry = (c: Collection, list: Entry[], i: number) =>
    loadDiagram(c, list[i]).then((d) => {
      leaveShared()
      setBrowse({ c, list, i })
      setLibrary('hidden')
      show(d)
    })
  const openCompare = (c: Collection, entries: Entry[]) =>
    Promise.all(entries.map((e) => loadDiagram(c, e))).then((ds) => {
      const merged = mergeLayouts(ds)
      merged.doc.title = UI.comparison
      leaveShared()
      setCompare({ c, entries, merged })
      setLayout(null)
      setSideBySide(false)
      setLibrary('hidden')
      show(merged.doc)
    })
  const openMine = () => {
    leaveShared()
    setLibrary('hidden')
    show(loadSaved())
  }
  const replace = (d: Diagram, ask = true) => {
    if (ask && !confirm(t('confirmReplace'))) return
    if (d === EXAMPLE) exampleSeen()
    leaveShared()
    setStep(null)
    setDoc(d)
    select(null)
    setMode(null)
  }

  const importFile = async (file: File) => {
    let data: unknown
    try {
      data = JSON.parse(await file.text())
    } catch {
      return alert(t('notJson'))
    }
    const r = Diagram.safeParse(data)
    if (r.success) replace(r.data)
    else alert(`${t('invalidFile')} ${r.error.issues[0].message}`)
  }

  const legendKinds = PIPE_KINDS.filter((k) => k !== 'other' && doc.edges.some((e) => e.data.kind === k))
  const fileName = tr(doc.title, lang).replace(/[^\p{L}\p{N}]+/gu, '-') || 'diagram'

  const exportFile = () => {
    const blob = new Blob([JSON.stringify(Diagram.parse(JSON.parse(snapshot(doc))), null, 2)], { type: 'application/json' })
    const a = document.createElement('a')
    a.href = URL.createObjectURL(blob)
    a.download = `${fileName}.json`
    a.click()
    URL.revokeObjectURL(a.href)
  }

  const exportImage = async () => {
    // Show the plain diagram: no ports, no selection. The active mode stays, so a mode can be exported.
    setEditing(false)
    setSel(null)
    setDoc((d) => ({ ...d, nodes: d.nodes.map((n) => ({ ...n, selected: false })), edges: d.edges.map((e) => ({ ...e, selected: false })) }))
    // Wait for the opacity transition of dimmed elements to end.
    await new Promise((r) => setTimeout(r, 300))
    const modeName = tr(doc.modes.find((m) => m.id === mode)?.name, lang)
    const title = [tr(doc.title, lang) || t('untitled'), modeName].filter(Boolean).join(' – ')
    const legend = legendKinds.map((k) => ({ label: t(`kind_${k}`), color: cssColor(`--${k}`), dashed: k === 'circulation' }))
    await exportPng(doc.nodes, title, legend, `${fileName}${modeName ? `-${modeName}` : ''}.png`)
  }

  const share = async () => {
    const url = location.origin + location.pathname + (await toFragment(doc))
    if (navigator.share) return navigator.share({ title: tr(doc.title, lang), url }).catch(() => {})
    await navigator.clipboard.writeText(url)
    alert(t('linkCopied'))
  }

  const editCopy = () => {
    if (!confirm(t('confirmReplace'))) return
    leaveShared()
    setEditing(true)
  }

  const addNode = (symbol: SymbolId) => {
    const c = document.querySelector('.canvas')!.getBoundingClientRect()
    const p = rf.current!.screenToFlowPosition({ x: c.x + c.width / 2, y: c.y + c.height / 2 })
    const id = uid(symbol)
    setDoc((d) => ({ ...d, nodes: [...d.nodes, { id, type: 'component', position: p, data: { symbol, label: {}, detail: {}, explanation: {} } }] }))
    select({ kind: 'node', id })
    setAdding(false)
  }

  const deleteSelected = () => {
    if (sel?.kind === 'node') rf.current?.deleteElements({ nodes: [{ id: sel.id }] })
    if (sel?.kind === 'edge') rf.current?.deleteElements({ edges: [{ id: sel.id }] })
    if (sel?.kind === 'marker')
      setDoc((d) => ({
        ...d,
        edges: d.edges.map((e) => (e.id === sel.edgeId ? { ...e, data: { ...e.data, markers: e.data.markers.filter((m) => m.id !== sel.id) } } : e)),
      }))
    select(null)
  }

  const steps = doc.walkthrough
  const focus = useMemo(
    () =>
      step !== null && steps[step]?.focus.length
        ? stepFocus(doc, steps[step].focus)
        : compare && layout !== null && !sel
          ? layoutIds(compare.merged, layout)
          : focusOf(doc, sel),
    [doc, sel, step, steps, compare, layout],
  )
  const badges = useMemo(
    () => (compare && layout === null && !sideBySide ? badgesOf(compare.merged, compare.entries.length) : undefined),
    [compare, layout, sideBySide],
  )
  const goTo = (i: number | null) => {
    setStep(i)
    setSel(null)
    setMode(i === null ? null : (steps[i].mode ?? null))
    setPanelOpen(true)
    const ids = i === null ? [] : [...stepFocus(doc, steps[i].focus)].filter((id) => doc.nodes.some((n) => n.id === id))
    setTimeout(() => rf.current?.fitView({ nodes: ids.length ? ids.map((id) => ({ id })) : undefined, padding: '12%', maxZoom: 1.5, duration: 300 }))
  }
  const panelSummary =
    (step !== null && `${t('step')} ${step + 1} ${t('of')} ${steps.length}`) ||
    tr(describe(doc, sel)?.title, lang) || tr(doc.modes.find((m) => m.id === mode)?.name, lang) || t(editing ? 'showPanel' : 'hint')

  // Pipes marked auto get their bends here, on each change. So they follow parts while someone drags them.
  const routed = useMemo(() => withAutoRoutes(doc).edges, [doc])
  // Frames sit behind all other symbols.
  const nodes = useMemo(() => doc.nodes.map((n) => (n.data.symbol === 'frame' ? { ...n, zIndex: -1 } : n)), [doc.nodes])
  // Contents of each frame being dragged, taken when the drag starts, so a frame does not pick up what it passes over.
  const frameDrags = useRef(new Map<string, Members>())
  const onNodesChange: OnNodesChange<FsNode> = (changes) =>
    setDoc((d) => {
      const moves = changes.getByType('position')
      let next = d
      for (const c of moves) {
        const f = d.nodes.find((n) => n.id === c.id)
        if (f?.data.symbol !== 'frame' || !c.position) continue
        let m = frameDrags.current.get(c.id)
        if (!m) frameDrags.current.set(c.id, (m = frameMembers(d, c.id, new Set(moves.map((x) => x.id)))))
        next = moveMembers(next, m, [c.position.x - f.position.x, c.position.y - f.position.y])
        if (!c.dragging) frameDrags.current.delete(c.id)
      }
      return { ...next, nodes: changes.applyTo(next.nodes as FsNode[]) as Diagram['nodes'] }
    })
  const onEdgesChange: OnEdgesChange<FsEdge> = (changes) =>
    setDoc((d) => ({ ...d, edges: changes.applyTo(d.edges as FsEdge[]) as Diagram['edges'] }))

  return (
    <LangContext value={lang}>
      <ViewContext value={{ sel, select, mode, editing, focus: editing ? null : focus, update: setDoc, badges }}>
        <div className={`app${editing ? ' is-editing' : ''}`}>
          <header className="bar">
            <button className="icon" aria-label={t('openLibrary')} onClick={() => (setEditing(false), setLibrary('open'))}>
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                <path d="M4 5h5v14H4zM10 5h5v14h-5zM16 6l4 1-3 13-4-1z" />
              </svg>
            </button>
            <h1>{tr(doc.title, lang) || t('untitled')}</h1>
            {compare ? null : shared || browse ? (
              <button onClick={editCopy}>{t('editCopy')}</button>
            ) : (
              <button className={editing ? 'on' : ''} onClick={() => (setEditing(!editing), setAdding(false), setStep(null))}>
                {editing ? t('done') : t('edit')}
              </button>
            )}
            <button onClick={() => setLang(lang === 'de' ? 'en' : 'de')}>{lang === 'de' ? 'EN' : 'DE'}</button>
            <details className="menu">
              <summary aria-label="Menu">⋯</summary>
              <div onClick={(e) => (e.currentTarget.parentElement as HTMLDetailsElement).removeAttribute('open')}>
                <button onClick={() => replace(EMPTY)}>{t('newDiagram')}</button>
                <button onClick={() => replace(EXAMPLE)}>{t('loadExample')}</button>
                <button onClick={() => fileInput.current?.click()}>{t('importJson')}</button>
                <button onClick={exportImage}>{t('exportImage')}</button>
                <button onClick={exportFile}>{t('exportJson')}</button>
                <button onClick={share}>{t('shareLink')}</button>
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
          {browse && (
            <nav className="tools browse">
              <button className="link" onClick={() => setLibrary('open')}>
                ‹ {tr(browse.c.title, lang)}
              </button>
              <span className="spacer" />
              <button className="icon" aria-label={t('previous')} onClick={() => openEntry(browse.c, browse.list, (browse.i - 1 + browse.list.length) % browse.list.length)}>
                ‹
              </button>
              <span className="count">
                {browse.i + 1} {t('of')} {browse.list.length}
              </span>
              <button className="icon" aria-label={t('nextDiagram')} onClick={() => openEntry(browse.c, browse.list, (browse.i + 1) % browse.list.length)}>
                ›
              </button>
            </nav>
          )}
          {compare && (
            <nav className="tools browse">
              <button className="link" onClick={() => setLibrary('open')}>
                ‹ {tr(compare.c.title, lang)}
              </button>
              <span className="spacer" />
              <span className="segmented">
                <button className={sideBySide ? '' : 'on'} aria-pressed={!sideBySide} onClick={() => setSideBySide(false)}>
                  {t('overlay')}
                </button>
                <button className={sideBySide ? 'on' : ''} aria-pressed={sideBySide} onClick={() => setSideBySide(true)}>
                  {t('sideBySide')}
                </button>
              </span>
            </nav>
          )}
          {compare && !sideBySide && (
            <nav className="modes">
              <button className={layout === null ? 'on' : ''} onClick={() => (setLayout(null), select(null))}>
                {t('all')}
              </button>
              {compare.entries.map((e, i) => (
                <button key={e.id} className={layout === i ? 'on' : ''} title={tr(e.title, lang)} onClick={() => (setLayout(i), select(null))}>
                  {t('layout')} {LETTERS[i]}
                </button>
              ))}
            </nav>
          )}
          {editing && (
            <nav className="tools">
              <button onClick={() => setAdding(true)}>{t('add')}</button>
              <button onClick={() => (history.current?.push(snapshot(doc)), restore(history.current?.undo()))}>{t('undo')}</button>
              <button onClick={() => restore(history.current?.redo())}>{t('redo')}</button>
              <button
                onClick={() =>
                  confirm(t('confirmTidy')) &&
                  setDoc((d) => ({ ...d, edges: d.edges.map((e) => ({ ...e, data: { ...e.data, route: 'auto', points: [] } })) }))
                }
              >
                {t('tidy')}
              </button>
              <button disabled={!sel} onClick={deleteSelected}>
                {t('delete')}
              </button>
            </nav>
          )}
          {(doc.modes.length > 0 || steps.length > 0) && (
            <nav className="modes">
              {steps.length > 0 && !editing && (
                <button className={step !== null ? 'on' : ''} onClick={() => goTo(step === null ? 0 : null)}>
                  ▶ {t('walkthrough')}
                </button>
              )}
              <button className={mode === null && step === null ? 'on' : ''} onClick={() => (setMode(null), setStep(null))}>
                {t('all')}
              </button>
              {doc.modes.map((m) => (
                <button key={m.id} className={mode === m.id && step === null ? 'on' : ''} onClick={() => (setMode(m.id), setStep(null), setPanelOpen(true))}>
                  {tr(m.name, lang)}
                </button>
              ))}
            </nav>
          )}
          <div className="body">
            <main className="canvas">
              {compare && sideBySide ? (
                <div className="side-by-side">
                  {compare.entries.map((e, i) => {
                    const ids = layoutIds(compare.merged, i)
                    return (
                      <figure key={e.id}>
                        <figcaption>
                          <b className="letter">{LETTERS[i]}</b> {tr(e.title, lang)}
                        </figcaption>
                        <ReactFlow
                          nodes={nodes.map((n) => (ids.has(n.id) ? n : { ...n, className: 'absent' }))}
                          edges={routed.filter((x) => ids.has(x.id))}
                          nodeTypes={nodeTypes}
                          edgeTypes={edgeTypes}
                          onNodeClick={(_, n) => select({ kind: 'node', id: n.id })}
                          onEdgeClick={(_, x) => select({ kind: 'edge', id: x.id })}
                          onPaneClick={() => select(null)}
                          connectionMode={ConnectionMode.Loose}
                          nodesDraggable={false}
                          nodesConnectable={false}
                          minZoom={0.1}
                          fitView
                          // All panes frame all parts, so they show the same scale and the same place for each part.
                          fitViewOptions={{ padding: '4%' }}
                          proOptions={{ hideAttribution: true }}
                        >
                          <ViewportPortal>
                            <ArrowDefs />
                          </ViewportPortal>
                        </ReactFlow>
                      </figure>
                    )
                  })}
                </div>
              ) : (
              <ReactFlow
                nodes={nodes}
                edges={routed}
                nodeTypes={nodeTypes}
                edgeTypes={edgeTypes}
                onInit={(i) => (rf.current = i)}
                onNodesChange={onNodesChange}
                onEdgesChange={onEdgesChange}
                onConnect={(c) => {
                  const id = uid('pipe')
                  const data = { kind: 'flow' as const, modes: [], points: [], route: 'auto' as const, label: {}, explanation: {}, markers: [] }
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
                fitViewOptions={{ padding: '4%' }}
              >
                <AutoFit of={editing || step !== null ? null : doc} />
                <Background />
                <Controls showInteractive={false} />
                {/* Inside the viewport, so image export copies the arrowheads too. */}
                <ViewportPortal>
                  <ArrowDefs />
                </ViewportPortal>
              </ReactFlow>
              )}
              {!editing && !(compare && sideBySide) && <div className="legend">
                {legendKinds.map((k) => (
                  <span key={k}>
                    <i className={`swatch pipe-${k}`} style={{ borderColor: `var(--${k})` }} />
                    {t(`kind_${k}`)}
                  </span>
                ))}
              </div>}
              {adding && <SymbolSheet onPick={addNode} onClose={() => setAdding(false)} />}
            </main>
            <section className={`sheet-panel${panelOpen ? '' : ' collapsed'}`}>
              <button className="sheet-toggle" aria-expanded={panelOpen} onClick={() => setPanelOpen(!panelOpen)}>
                <span className="grip" aria-hidden="true" />
                <span className="sheet-title">{panelOpen ? t('hidePanel') : panelSummary}</span>
                <span aria-hidden="true">{panelOpen ? '⌄' : '⌃'}</span>
              </button>
              {editing ? (
                <EditPanel doc={doc} sel={sel} update={setDoc} select={select} />
              ) : (
                <Panel
                  doc={doc}
                  sel={sel}
                  mode={doc.modes.find((m) => m.id === mode)}
                  notice={
                    compare ? (
                      sideBySide ? undefined : layout === null ? t('compareHint') : t('compareLayoutHint')
                    ) : shared ? (
                      t('sharedView')
                    ) : browse ? (
                      t('fromCollection')
                    ) : oldExample ? (
                      <>
                        {t('newExample')}
                        <span className="row">
                          <button className="on" onClick={() => replace(EXAMPLE, false)}>
                            {t('loadNewExample')}
                          </button>
                          <button onClick={exampleSeen}>{t('keepMine')}</button>
                        </span>
                      </>
                    ) : undefined
                  }
                  tour={step === null ? undefined : { step, goTo }}
                >
                  {browse && !sel && step === null && (
                    <>
                      <h2>{tr(browse.list[browse.i].title, lang)}</h2>
                      <p>{tr(browse.list[browse.i].summary, lang)}</p>
                      <EntryInfo e={browse.list[browse.i]} />
                    </>
                  )}
                  {compare && <CompareInfo merged={compare.merged} entries={compare.entries} select={select} />}
                </Panel>
              )}
            </section>
          </div>
        </div>
        {library !== 'closed' && (
          <div className="library-layer" hidden={library === 'hidden'}>
            <Library
              mine={shared || browse || compare ? loadSaved() : doc}
              onCompare={openCompare}
              onOpenMine={openMine}
              onOpen={openEntry}
              onClose={() => setLibrary('hidden')}
            />
          </div>
        )}
      </ViewContext>
    </LangContext>
  )
}
