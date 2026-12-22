import { Background, ConnectionMode, Controls, ReactFlow, useNodesInitialized, useReactFlow, ViewportPortal, type OnEdgesChange, type OnNodesChange, type ReactFlowInstance } from '@xyflow/react'
import { useEffect, useEffectEvent, useMemo, useRef, useState } from 'react'
import { Diagram, PIPE_KINDS, type SymbolId } from './diagram/schema'
import { EditPanel, SymbolSheet, uid } from './Editor'
import { EXAMPLE, EXAMPLE_VERSION, isOldExample } from './examples'
import { ArrowDefs, ComponentNode, PipeEdge, ViewContext, type FsEdge, type FsNode, type Selection } from './flow'
import { focusOf, stepFocus } from './diagram/focus'
import { frameMembers, moveMembers, type Members } from './diagram/frames'
import { withAutoRoutes } from './diagram/avoid'
import { tall } from './diagram/tall'
import { Choice, Menu, MenuItem } from './Menu'
import { fromUrl, toUrl, type Route } from './route'
import { ThemeSwitch } from './Theme'
import { EditZoom, TallFit, tallLimits, useSmallScreen, useTallScreen } from './TallView'
import { fromFragment, LinkError, toFragment } from './diagram/share'
import { exportPng, cssColor } from './exportImage'
import { History, snapshot } from './history'
import { initialLang, LangContext, tr, UI, type Lang } from './i18n'
import { Card, describe, Detail, Panel } from './Panel'
import { COLLECTIONS, compareNames, loadDiagram, type Collection, type Entry, type Facet } from './collections'
import { EntryInfo } from './EntryInfo'
import { Builder, SystemLine, type Question, type Trial } from './Explore'
import { Library } from './Library'
import { newParts } from './explore'
import { inOwnPlaces, isClose, layoutDoc, mergeLayouts, spotlight, type Merged } from './diagram/merge'
import { CompareCard, CompareTable } from './Compare'

const nodeTypes = { component: ComponentNode }
const edgeTypes = { pipe: PipeEdge }
const STORAGE_KEY = 'flowscheme.diagram'
// Version of the example the user last loaded or chose to skip.
const EXAMPLE_KEY = 'flowscheme.exampleVersion'
// What was on screen last: 'mine' for the saved diagram, or the id of a collection entry.
const VIEW_KEY = 'flowscheme.view'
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

/** What the address without a page shows: the last diagram, or the first one of the collection. */
function homeRoute(): Route {
  const view = localStorage.getItem(VIEW_KEY)
  if (view === 'mine') return { page: 'mine' }
  const find = (test: (c: Collection, e: Entry) => boolean) => COLLECTIONS.flatMap((c) => c.entries.filter((e) => test(c, e)).map((e) => ({ c, e })))[0]
  const first = find((_, e) => e.id === view) ?? find((c, e) => e.id === c.start)
  return first ? { page: 'setup', ...first } : { page: 'mine' }
}

/** What the browser keeps with a page: the list that a setup was opened from. */
type PageState = { list?: string[] } | null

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
  // While someone edits on a phone, the panel can collapse to one line. A new selection opens it.
  const [panelOpen, setPanelOpen] = useState(() => !matchMedia('(max-width: 899px)').matches)
  // Index of the walkthrough step on screen, or null outside the walkthrough.
  const [step, setStep] = useState<number | null>(null)
  const select = (s: Selection) => {
    setSel(s)
    setCardOff(!s)
    setModeList(false)
    setStep(null)
    if (s) setPanelOpen(true)
  }
  const [mode, setMode] = useState<string | null>(null)
  const [editing, setEditing] = useState(false)
  const [adding, setAdding] = useState(false)
  // An image always shows the wide diagram.
  const [exporting, setExporting] = useState(false)
  const tallScreen = useTallScreen()
  // A phone has no panel. A small card explains one thing at a time, and a sheet holds the rest.
  const smallScreen = useSmallScreen()
  const small = smallScreen && !editing
  const [cardOff, setCardOff] = useState(false)
  const [cover, setCover] = useState(0)
  const [about, setAbout] = useState(false)
  const [modeList, setModeList] = useState(false)
  // True while the app shows a diagram from a share link. Such a diagram is not saved.
  const [shared, setShared] = useState(false)
  // The collection list a diagram was opened from, and its place in that list. Such a diagram is not saved either.
  const [browse, setBrowse] = useState<{ c: Collection; list: Entry[]; i: number; trial?: Trial } | null>(null)
  // The place whose choices are on screen.
  const [question, setQuestion] = useState<Question>()
  // On a phone, the questions about the setup open in a sheet. A wide screen shows them in the panel.
  const [building, setBuilding] = useState(false)
  // True until the first page is loaded.
  const [start, setStart] = useState(true)
  // The layouts under comparison and their merged diagram. Such a diagram is not saved either.
  const [compare, setCompare] = useState<{ c: Collection; entries: Entry[]; merged: Merged } | null>(null)
  // Index of the setup on screen in a comparison.
  const [layout, setLayout] = useState(0)
  // The collection that the library shows, or none for its first page.
  const [shelf, setShelf] = useState<Collection>()
  const [sideBySide, setSideBySide] = useState(false)
  // The library mounts on first use and then stays, so its search and filters survive a look at a diagram.
  const [library, setLibrary] = useState<'closed' | 'open' | 'hidden'>('closed')
  // Entries to compare with, picked before the library opens.
  const [pick, setPick] = useState<{ c: Collection; entries: Entry[]; n: number }>()
  const rf = useRef<ReactFlowInstance<Diagram['nodes'][number], Diagram['edges'][number]>>(null)
  const history = useRef<History>(null)
  const fileInput = useRef<HTMLInputElement>(null)
  const t = (k: keyof typeof UI) => tr(UI[k], lang)

  useEffect(() => {
    document.documentElement.lang = lang
  }, [lang])

  // Save each change, and record it for undo once the user pauses.
  useEffect(() => {
    const s = snapshot(doc)
    if (shared || browse || compare) return
    localStorage.setItem(STORAGE_KEY, s)
    history.current ??= new History(s)
    const timer = setTimeout(() => history.current!.push(s), 400)
    return () => clearTimeout(timer)
  }, [doc, shared, browse, compare])

  const entry = browse?.list[browse.i]
  useEffect(() => {
    if (!start && !shared && !compare) localStorage.setItem(VIEW_KEY, entry?.id ?? 'mine')
  }, [start, shared, compare, entry])
  const pageTitle = library === 'open' ? (shelf ? tr(shelf.title, lang) : t('library')) : compare ? t('comparison') : tr(doc.title, lang)
  useEffect(() => {
    document.title = pageTitle ? `${pageTitle} · flowscheme` : 'flowscheme'
  }, [pageTitle])

  const restore = (s: string | undefined) => {
    if (!s) return
    setDoc(JSON.parse(s))
    // The selected part may not exist in the older version.
    setSel(null)
  }
  const leaveShared = () => {
    setShared(false)
    setBrowse(null)
    setCompare(null)
    history.current = null
  }
  const show = (d: Diagram) => {
    setDoc(d)
    setEditing(false)
    setStep(null)
    setSel(null)
    setMode(null)
  }
  // The URL of the diagram on screen. The library lies over it, so it stays loaded.
  const shown = useRef('')
  // Counts the pages opened, so a slow load never replaces a newer page.
  const turn = useRef(0)
  /** Load what a URL names. `trial` belongs to a swap: it keeps the questions and the operating mode, so the two diagrams stay easy to compare. */
  const open = async (route: Route, state: PageState = null, swap?: { trial?: Trial }): Promise<void> => {
    const now = ++turn.current
    if (!swap) {
      setQuestion(undefined)
      setBuilding(false)
      setBrowse((b) => b && { ...b, trial: undefined })
    }
    setAbout(false)
    if (route.page === 'home') {
      const next = homeRoute()
      window.history.replaceState(null, '', toUrl(next))
      return open(next)
    }
    if (route.page === 'library') {
      setEditing(false)
      setShelf(route.c)
      setLibrary('open')
      return
    }
    setLibrary((l) => (l === 'closed' ? l : 'hidden'))
    const url = toUrl(route)
    if (shown.current === url) return
    if (route.page === 'mine') {
      leaveShared()
      show(loadSaved())
    } else if (route.page === 'setup') {
      const { c, e } = route
      const d = await loadDiagram(c, e)
      if (now !== turn.current) return
      const list = state?.list?.flatMap((id) => c.entries.find((x) => x.id === id) ?? []) ?? []
      leaveShared()
      setBrowse({ c, list: list.includes(e) ? list : [e], i: Math.max(0, list.indexOf(e)), trial: swap?.trial })
      show(d)
      if (swap) setMode(d.modes.some((m) => m.id === mode) ? mode : null)
      setCardOff(true)
    } else {
      const { c, entries, k } = route
      const merged = mergeLayouts(await Promise.all(entries.map((e) => loadDiagram(c, e))))
      if (now !== turn.current) return
      leaveShared()
      setCompare({ c, entries, merged })
      setLayout(k)
      setSideBySide(false)
      setCardOff(false)
      show(layoutDoc(merged, k, tallScreen))
    }
    shown.current = url
  }
  // True while Undo goes back to the page where the trial started.
  const undoing = useRef(false)
  /** Load what the address bar shows, at the start and after Back and Forward. */
  const openAddress = useEffectEvent(async () => {
    try {
      const d = await fromFragment(location.hash)
      const swap = undoing.current ? {} : undefined
      undoing.current = false
      if (!d) return await open(fromUrl(location), window.history.state as PageState, swap)
      leaveShared()
      setLibrary((l) => (l === 'closed' ? l : 'hidden'))
      setShared(true)
      show(d)
      setCardOff(false)
      shown.current = location.href
    } catch (e) {
      if (!(e instanceof LinkError)) throw e
      alert(e.message !== 'broken' ? `${t('invalidLink')} ${e.message}` : t('brokenLink'))
      if (!shown.current) await open({ page: 'home' })
    }
  })
  useEffect(() => {
    const load = () => openAddress().finally(() => setStart(false))
    load()
    addEventListener('popstate', load)
    return () => removeEventListener('popstate', load)
  }, [])
  /** Go to a page inside the app. Each page is one step for the Back button. */
  const go = (route: Route, state: PageState = null) => {
    const url = toUrl(route)
    if (url !== location.pathname + location.search || location.hash) window.history.pushState(state, '', url)
    return open(route, state)
  }
  const openEntry = (c: Collection, list: Entry[], i: number) => go({ page: 'setup', c, e: list[i] }, { list: list.map((e) => e.id) })
  /** Show another setup of a trial. The whole trial is one step for the Back button. */
  const tryOut = (to: Entry, trail: Entry[]) => {
    const { c, list, i, trial } = browse!
    const start = trial?.start ?? { entry: list[i], doc }
    if (to === start.entry) {
      undoing.current = true
      return window.history.back()
    }
    const route: Route = { page: 'setup', c, e: to }
    if (trial) window.history.replaceState(null, '', toUrl(route))
    else window.history.pushState(null, '', toUrl(route))
    void open(route, null, { trial: { start, trail } })
  }
  const endTrial = () => {
    setBuilding(false)
    setQuestion(undefined)
    setBrowse((b) => b && { ...b, trial: undefined })
  }
  const openCompare = (c: Collection, entries: Entry[]) => go({ page: 'compare', c, entries, k: 0 })
  const openMine = () => go({ page: 'mine' })
  const openLibrary = (c = shelf) => go({ page: 'library', c })
  const closeLibrary = () => {
    if (!shown.current) return void go({ page: 'home' })
    window.history.pushState(null, '', shown.current)
    setLibrary('hidden')
  }
  /** The diagram on screen is now the user's own, so it gets that address. */
  const nowMine = () => {
    leaveShared()
    const url = toUrl({ page: 'mine' })
    if (shown.current !== url) window.history.pushState(null, '', url)
    shown.current = url
  }
  const replace = (d: Diagram, ask = true) => {
    if (ask && !confirm(t('confirmReplace'))) return
    if (d === EXAMPLE) exampleSeen()
    nowMine()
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

  const legendKinds = PIPE_KINDS.filter((k) => doc.edges.some((e) => e.data.kind === k && (k !== 'other' || e.data.modes.length > 0)))
  const legendName = (k: (typeof PIPE_KINDS)[number]) => t(k === 'other' ? 'legendOther' : `kind_${k}`)
  // A comparison shares and exports the setup on screen, without the parts of the others.
  const single = compare ? compare.merged.layouts[layout] : doc
  const fileName = tr(doc.title, lang).replace(/[^\p{L}\p{N}]+/gu, '-') || 'diagram'

  const exportFile = () => {
    const blob = new Blob([JSON.stringify(Diagram.parse(JSON.parse(snapshot(single))), null, 2)], { type: 'application/json' })
    const a = document.createElement('a')
    a.href = URL.createObjectURL(blob)
    a.download = `${fileName}.json`
    a.click()
    URL.revokeObjectURL(a.href)
  }

  const exportImage = async () => {
    // Show the plain diagram: no ports, no selection. The active mode stays, so a mode can be exported.
    setEditing(false)
    setSideBySide(false)
    setExporting(true)
    setSel(null)
    // An image shows the wide view, so a compared setup needs its own places.
    const plain = compare ? inOwnPlaces(compare.merged, layout) : doc
    setDoc({ ...plain, nodes: plain.nodes.map((n) => ({ ...n, selected: false })), edges: plain.edges.map((e) => ({ ...e, selected: false })) })
    // Wait for the opacity transition of dimmed elements to end.
    await new Promise((r) => setTimeout(r, 300))
    const modeName = tr(doc.modes.find((m) => m.id === mode)?.name, lang)
    const title = [tr(doc.title, lang) || t('untitled'), modeName].filter(Boolean).join(' – ')
    const legend = legendKinds.map((k) => ({ label: legendName(k), color: cssColor(`--${k}`), dashed: k === 'circulation' }))
    await exportPng(withAutoRoutes(plain), title, legend, `${fileName}${modeName ? `-${modeName}` : ''}.png`).finally(() => {
      setExporting(false)
      if (compare) setDoc(layoutDoc(compare.merged, layout, tallScreen))
    })
  }

  const share = async () => {
    const url = location.origin + toUrl({ page: 'home' }) + (await toFragment(single))
    if (navigator.share) return navigator.share({ title: tr(doc.title, lang), url }).catch(() => {})
    await navigator.clipboard.writeText(url)
    alert(t('linkCopied'))
  }

  const editCopy = () => {
    if (!confirm(t('confirmReplace'))) return
    nowMine()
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

  // When a phone turns, a comparison changes between shared places and own places.
  const [wasTall, setWasTall] = useState(tallScreen)
  if (wasTall !== tallScreen) {
    setWasTall(tallScreen)
    if (compare) setDoc(layoutDoc(compare.merged, layout, tallScreen))
  }

  const steps = doc.walkthrough
  // A phone shows a turned copy, from top to bottom. The document stays wide, so editing and sharing do not change.
  const isTall = tallScreen && !editing && !exporting && !(compare && sideBySide)
  const place = browse && sel?.kind === 'node' ? browse.c.facets.find((f) => f.parts.includes(sel.id)) : undefined
  // In a comparison: what sets the setup on screen apart.
  const spot = useMemo(() => (compare && !sideBySide && isClose(compare.merged) ? spotlight(compare.merged, layout) : undefined), [compare, layout, sideBySide])
  const focus = useMemo(
    // An operating mode shows the flow through the whole setup, so nothing fades then.
    () => (step !== null && steps[step]?.focus.length ? stepFocus(doc, steps[step].focus) : (focusOf(doc, sel) ?? (mode === null ? spot?.bright : null) ?? null)),
    [doc, sel, mode, step, steps, spot],
  )
  const ghosts = useMemo(() => (spot ? new Set(spot.missing) : undefined), [spot])
  // Parts that a trial added stand out until something else is selected. In a comparison, the parts that differ stand out.
  const fresh = useMemo(() => {
    if (spot) return new Set([...spot.own, ...spot.altered])
    return browse?.trial && !sel && step === null && mode === null ? new Set(newParts(browse.trial.start.doc, doc).map((n) => n.id)) : undefined
  }, [spot, browse, sel, step, mode, doc])
  const openLayout = (k: number, x: Selection = null) => {
    setLayout(k)
    // Another tab is not another page.
    const url = toUrl({ page: 'compare', c: compare!.c, entries: compare!.entries, k })
    window.history.replaceState(null, '', url)
    shown.current = url
    const d = layoutDoc(compare!.merged, k, tallScreen)
    setDoc(d)
    setMode((m) => (d.modes.some((y) => y.id === m) ? m : null))
    setStep(null)
    select(x)
    setCardOff(false)
  }
  const goTo = (i: number | null) => {
    setStep(i)
    setSel(null)
    setMode(i === null ? null : (steps[i].mode ?? null))
    setCardOff(false)
    // The tall view keeps its zoom and brings the parts of the step into view itself.
    if (isTall) return
    const ids = i === null ? [] : [...stepFocus(doc, steps[i].focus)].filter((id) => doc.nodes.some((n) => n.id === id))
    setTimeout(() => rf.current?.fitView({ nodes: ids.length ? ids.map((id) => ({ id })) : undefined, padding: '12%', maxZoom: 1.5, duration: 300 }))
  }
  // Escape closes what is on top.
  const escape = useEffectEvent((e: KeyboardEvent) => {
    if (e.key !== 'Escape' || e.defaultPrevented) return
    if (about) setAbout(false)
    else if (library === 'open') closeLibrary()
    else if (modeList) setModeList(false)
    else if (step !== null) goTo(null)
    else if (sel) select(null)
    else if (building || browse?.trial) endTrial()
    else setCardOff(true)
  })
  useEffect(() => {
    addEventListener('keydown', escape)
    return () => removeEventListener('keydown', escape)
  }, [])
  const watch = step !== null ? (steps[step]?.focus ?? []) : sel ? ['edgeId' in sel ? sel.edgeId : sel.id] : building && fresh ? [...fresh] : []
  const names = compare ? compareNames(compare.c, compare.entries) : []
  const panelSummary =
    (step !== null && `${t('step')} ${step + 1} ${t('of')} ${steps.length}`) ||
    tr(describe(doc, sel)?.title, lang) || tr(doc.modes.find((m) => m.id === mode)?.name, lang) || tr(entry?.title, lang) || t(editing ? 'showPanel' : 'hint')

  // Pipes marked auto get their bends here, on each change. So they follow parts while someone drags them.
  const view = useMemo(() => {
    if (isTall) return tall(doc, spot?.all)
    return withAutoRoutes(spot ? { ...doc, edges: doc.edges.filter((e) => spot.all.has(e.id)) } : doc)
  }, [doc, isTall, spot])
  const routed = view.edges
  const limits = useMemo(() => (isTall ? tallLimits(view, cover * 2) : undefined), [view, isTall, cover])
  // Frames sit behind all other symbols.
  const nodes = useMemo(() =>
      view.nodes
        // A missing part leaves an outline. A missing junction or frame leaves nothing.
        .filter((n) => !spot || spot.all.has(n.id) || spot.missing.includes(n.id))
        .map((n) => (n.data.symbol === 'frame' ? { ...n, zIndex: -1 } : n)),
    [view.nodes, spot],
  )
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

  const activeMode = doc.modes.find((m) => m.id === mode)
  const pickMode = (id: string | null) => {
    setMode(id)
    setStep(null)
    setSel(null)
    setCardOff(id === null)
    setModeList(false)
  }
  // On a phone the modes sit in one button near the thumb. It stands above the card, so a person can switch modes without closing it.
  const modeButton = small && step === null && !sel && !building && (doc.modes.length > 0 || steps.length > 0) && (
    <div className="mode-button" style={{ bottom: `calc(${Math.max(cover, 10)}px + env(safe-area-inset-bottom))` }}>
      {modeList ? (
        <div role="group" aria-label={t('modes')}>
          {steps.length > 0 && (
            <button
              onClick={() => {
                setModeList(false)
                goTo(0)
              }}
            >
              ▶ {t('walkthrough')}
            </button>
          )}
          {[{ id: null, name: UI.all }, ...doc.modes].map((m) => (
            <button key={m.id ?? ''} className={mode === m.id ? 'on' : ''} aria-pressed={mode === m.id} onClick={() => pickMode(m.id)}>
              {tr(m.name, lang)}
            </button>
          ))}
        </div>
      ) : (
        <button aria-label={`${t('modes')}: ${tr(activeMode?.name, lang) || t('all')}`} aria-expanded={false} onClick={() => setModeList(true)}>
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" aria-hidden="true">
            <path d="M4 7h9M17 7h3M4 17h3M11 17h9" />
            <circle cx="15" cy="7" r="2" />
            <circle cx="9" cy="17" r="2" />
          </svg>
          {tr(activeMode?.name, lang) || t('all')}
        </button>
      )}
    </div>
  )

  // Over the canvas on a wide screen, in the panel on a phone.
  const legend = (
    <div className="legend">
      {legendKinds.map((k) => (
        <span key={k}>
          <i className={`swatch pipe-${k}`} style={{ borderColor: `var(--${k})` }} />
          {legendName(k)}
        </span>
      ))}
    </div>
  )

  const notice = compare ? (
      sideBySide ? undefined : (
        <CompareCard merged={compare.merged} k={layout} />
      )
    ) : shared ? (
      t('sharedView')
    ) : browse ? undefined : oldExample ? (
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
  const guide = entry ? (
    <>
      <h2>{tr(entry.title, lang)}</h2>
      <p>{tr(entry.summary, lang)}</p>
      <EntryInfo e={entry} />
    </>
  ) : (
    compare && (
      <CompareTable
        c={compare.c}
        merged={compare.merged}
        entries={compare.entries}
        select={(k, x) => {
          setAbout(false)
          setSideBySide(false)
          openLayout(k, x)
        }}
      />
    )
  )
  /** Go from a part to the question about its place. */
  const askAbout = (f: Facet) => {
    select(null)
    setQuestion({ f, from: entry! })
    setBuilding(true)
  }
  const changeName = place && (lang === 'de' ? `${tr(place.label, lang)} ändern` : `Change ${tr(place.label, lang).toLowerCase()}`)
  const change = place && (
    <p className="row">
      <button onClick={() => askAbout(place)}>{changeName}</button>
    </p>
  )
  const builder = browse && entry && (
    <Builder
      c={browse.c}
      e={entry}
      doc={doc}
      trial={browse.trial}
      question={question}
      ask={setQuestion}
      onPick={(e) => tryOut(e, [...(browse.trial?.trail ?? []), entry])}
      onUndo={() => tryOut(browse.trial!.trail.at(-1)!, browse.trial!.trail.slice(0, -1))}
      onDone={small || browse.trial ? endTrial : undefined}
      onCompare={() => openCompare(browse.c, [browse.trial!.start.entry, entry])}
      select={select}
    />
  )
  const hasDetail = step !== null || sel !== null || activeMode !== undefined
  const card = small && building && !hasDetail && !about ? (
    <Card className="builder-sheet" onHeight={setCover}>
      {builder}
    </Card>
  ) : small && !cardOff && !about && (hasDetail || notice) && (
    <Card
      onClose={() => {
        if (step !== null) goTo(null)
        select(null)
      }}
      onHeight={setCover}
    >
      {hasDetail ? <Detail doc={doc} sel={sel} mode={activeMode} tour={step === null ? undefined : { step, goTo }} /> : notice}
      {!hasDetail && shared && <p className="disclaimer">{t('disclaimer')}</p>}
      {compare && !hasDetail && (
        <button className="link card-more" onClick={() => setAbout(true)}>
          {t('inWords')}
        </button>
      )}
      {place && (
        <button className="link card-more" onClick={() => askAbout(place)}>
          {changeName}
        </button>
      )}
    </Card>
  )

  return (
    <LangContext value={lang}>
      <ViewContext value={{ sel, select, mode, editing, focus: editing ? null : focus, update: setDoc, fresh, ghosts }}>
        <div className={`app${editing ? ' is-editing' : ''}`}>
          <header className="bar">
            <button className="icon" aria-label={t('openLibrary')} onClick={() => (setPick(undefined), openLibrary())}>
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                <path d="M4 5h5v14H4zM10 5h5v14h-5zM16 6l4 1-3 13-4-1z" />
              </svg>
            </button>
            <h1>{compare ? t('comparison') : tr(doc.title, lang) || t('untitled')}</h1>
            {small && (
              <button className="icon" aria-label={t('about')} onClick={() => setAbout(true)}>
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" aria-hidden="true">
                  <circle cx="12" cy="12" r="9" />
                  <path d="M12 11v5M12 7.500v.01" />
                </svg>
              </button>
            )}
            {compare ? null : shared || browse ? (
              <button className={browse ? 'wide-only' : ''} onClick={editCopy}>{t('editCopy')}</button>
            ) : (
              <button className={editing ? 'on' : ''} onClick={() => (setEditing(!editing), setAdding(false), setStep(null))}>
                {editing ? t('done') : t('edit')}
              </button>
            )}
            {!smallScreen && <button onClick={() => setLang(lang === 'de' ? 'en' : 'de')}>{lang === 'de' ? 'EN' : 'DE'}</button>}
            <Menu>
              <div className="menu-tiles">
                {(browse || compare) && (
                  <MenuItem
                    icon="compare"
                    label={t('compare')}
                    onClick={() => {
                      const n = (pick?.n ?? 0) + 1
                      setPick(compare ? { c: compare.c, entries: compare.entries, n } : { c: browse!.c, entries: [entry!], n })
                      openLibrary((compare ?? browse)!.c)
                    }}
                  />
                )}
                {compare && smallScreen && <MenuItem icon="layout" label={t(sideBySide ? 'oneByOne' : 'sideBySide')} onClick={() => setSideBySide(!sideBySide)} />}
                {browse && smallScreen && <MenuItem icon="edit" label={t('editCopyShort')} onClick={editCopy} />}
                <MenuItem icon="share" label={t('share')} onClick={share} />
                <MenuItem icon="image" label={t('image')} onClick={exportImage} />
                <MenuItem icon="save" label={t('file')} onClick={exportFile} />
              </div>
              <h2>{t('myDiagram')}</h2>
              {(browse || shared || compare) && <MenuItem icon="open" label={t('open')} onClick={openMine} />}
              <MenuItem icon="add" label={t('newDiagram')} onClick={() => replace(EMPTY)} />
              <MenuItem icon="example" label={t('loadExample')} onClick={() => replace(EXAMPLE)} />
              <MenuItem icon="load" label={t('importFile')} onClick={() => fileInput.current?.click()} />
              <h2>{t('settings')}</h2>
              {smallScreen && <Choice label={t('language')} value={lang} options={[['en', 'English'], ['de', 'Deutsch']]} onPick={(l) => setLang(l as Lang)} />}
              <ThemeSwitch />
            </Menu>
            <input
              ref={fileInput}
              type="file"
              accept=".json,application/json"
              hidden
              onChange={(e) => (e.target.files?.[0] && importFile(e.target.files[0]), (e.target.value = ''))}
            />
          </header>
          {browse && browse.list.length > 1 && (
            <nav className="tools browse">
              <button className="link" onClick={() => openLibrary(browse.c)}>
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
          {smallScreen && browse && entry && <SystemLine c={browse.c} e={entry} open={building} onChange={() => (building ? endTrial() : (select(null), setMode(null), setBuilding(true)))} />}
          {compare && !smallScreen && (
            <nav className="tools browse">
              <button className="link" onClick={() => openLibrary(compare.c)}>
                ‹ {tr(compare.c.title, lang)}
              </button>
              <span className="spacer" />
              <span className="segmented">
                <button className={sideBySide ? '' : 'on'} aria-pressed={!sideBySide} onClick={() => setSideBySide(false)}>
                  {t('oneByOne')}
                </button>
                <button className={sideBySide ? 'on' : ''} aria-pressed={sideBySide} onClick={() => setSideBySide(true)}>
                  {t('sideBySide')}
                </button>
              </span>
            </nav>
          )}
          {compare && !sideBySide && (
            <nav className="modes setups">
              {compare.entries.map((e, i) => (
                <button key={e.id} className={layout === i ? 'on' : ''} aria-pressed={layout === i} title={tr(e.title, lang)} onClick={() => openLayout(i)}>
                  {tr(names[i], lang)}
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
          {!small && (doc.modes.length > 0 || steps.length > 0) && (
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
                <button key={m.id} className={mode === m.id && step === null ? 'on' : ''} onClick={() => (setMode(m.id), setStep(null), setSel(null), setCardOff(false))}>
                  {tr(m.name, lang)}
                </button>
              ))}
            </nav>
          )}
          <div className="body" hidden={start}>
            <main
              className={`canvas${isTall ? ' is-tall' : ''}`}
              // React Flow makes parts and pipes focusable, but Enter does not reach onNodeClick.
              onKeyDown={(e) => {
                const el = e.target as HTMLElement
                const id = el.dataset.id
                if (e.key !== 'Enter' || !id) return
                if (el.matches('.react-flow__node')) select({ kind: 'node', id })
                if (el.matches('.react-flow__edge')) select({ kind: 'edge', id })
              }}
            >
              {compare && sideBySide ? (
                <div className="side-by-side">
                  {compare.entries.map((e, i) => {
                    const pane = withAutoRoutes(inOwnPlaces(compare.merged, i))
                    return (
                      <figure key={e.id}>
                        <figcaption>{tr(names[i], lang)}</figcaption>
                        <ReactFlow
                          nodes={pane.nodes.map((n) => (n.data.symbol === 'frame' ? { ...n, zIndex: -1 } : n))}
                          edges={pane.edges}
                          nodeTypes={nodeTypes}
                          edgeTypes={edgeTypes}
                          onNodeClick={(_, n) => openLayout(i, { kind: 'node', id: n.id })}
                          onEdgeClick={(_, x) => openLayout(i, { kind: 'edge', id: x.id })}
                          onPaneClick={() => select(null)}
                          connectionMode={ConnectionMode.Loose}
                          nodesDraggable={false}
                          nodesConnectable={false}
                          minZoom={0.1}
                          fitView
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
                // The ports move to other sides, so React Flow starts again.
                key={isTall ? 'tall' : 'wide'}
                nodes={nodes}
                edges={routed}
                translateExtent={limits}
                panOnScroll={isTall}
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
                attributionPosition={small ? 'bottom-center' : 'bottom-right'}
                fitView={!isTall}
                fitViewOptions={{ padding: '4%' }}
              >
                {isTall ? <TallFit of={view} ids={watch} cover={cover} group={compare?.entries.map((e) => e.id).join() ?? ''} /> : editing && smallScreen ? <EditZoom of={doc} sel={sel} /> : <AutoFit of={editing || step !== null ? null : doc} />}
                <Background />
                {!isTall && <Controls showInteractive={false} />}
                {/* Inside the viewport, so image export copies the arrowheads too. */}
                <ViewportPortal>
                  <ArrowDefs />
                </ViewportPortal>
              </ReactFlow>
              )}
              {!editing && !(compare && sideBySide) && legend}
              {modeButton}
              {card}
              {adding && <SymbolSheet onPick={addNode} onClose={() => setAdding(false)} />}
            </main>
            {!small && <section className={`sheet-panel${panelOpen ? '' : ' collapsed'}`}>
              <button className="sheet-toggle" aria-expanded={panelOpen} onClick={() => setPanelOpen(!panelOpen)}>
                <span className="grip" aria-hidden="true" />
                <span className="sheet-title">{panelOpen ? t('hidePanel') : panelSummary}</span>
                <span aria-hidden="true">{panelOpen ? '⌄' : '⌃'}</span>
              </button>
              {editing ? (
                <EditPanel doc={doc} sel={sel} update={setDoc} select={select} />
              ) : (
                <Panel
                  legend={legend}
                  doc={doc}
                  sel={sel}
                  mode={activeMode}
                  notice={notice}
                  curated={Boolean(browse || compare)}
                  hint={compare ? undefined : 'hint'}
                  tour={step === null ? undefined : { step, goTo }}
                >
                  {!sel && step === null && builder}
                  {!sel && step === null && !compare && guide}
                  {change}
                  {compare && guide}
                </Panel>
              )}
            </section>}
          </div>
        </div>
        {small && about && (
          <div className="scrim" onClick={(e) => e.target === e.currentTarget && setAbout(false)}>
            <div className="filter-sheet about panel" role="dialog" aria-modal="true" aria-label={t('about')}>
              <div className="row-between">
                <h2>{t(compare ? 'comparison' : 'about')}</h2>
                <button autoFocus onClick={() => setAbout(false)}>
                  {t('close')}
                </button>
              </div>
              {legend}
              {guide || (
                <>
                  <h2>{tr(doc.title, lang) || t('untitled')}</h2>
                  <p className="tags">
                    {doc.tags.map((tag) => (
                      <span key={tag}>{tag}</span>
                    ))}
                  </p>
                </>
              )}
              <p className="disclaimer">{t(browse || compare ? 'advice' : 'disclaimer')}</p>
            </div>
          </div>
        )}
        {library !== 'closed' && (
          <div className="library-layer" hidden={library === 'hidden'}>
            <Library
              // A new pick starts the library again.
              key={pick?.n ?? 0}
              pick={pick}
              mine={shared || browse || compare ? loadSaved() : doc}
              onCompare={openCompare}
              onOpenMine={openMine}
              onOpen={openEntry}
              shelf={shelf}
              onShelf={(c) => go({ page: 'library', c })}
              onClose={closeLibrary}
            />
          </div>
        )}
      </ViewContext>
    </LangContext>
  )
}
