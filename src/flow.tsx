import {
  BaseEdge,
  EdgeLabelRenderer,
  Handle,
  NodeResizer,
  Position,
  useInternalNode,
  useReactFlow,
  type Edge,
  type EdgeProps,
  type Node,
  type NodeProps,
} from '@xyflow/react'
import { createContext, useContext, type PointerEvent } from 'react'
import { PIPE_KINDS, type Diagram, type DiagramEdge, type DiagramNode } from './diagram/schema'
import { pointAt, toPath, type Pt } from './diagram/geometry'
import { useTr } from './i18n'
import { SYMBOLS } from './symbols'

export type FsNode = Node<DiagramNode['data'], 'component'>
export type FsEdge = Edge<DiagramEdge['data'], 'pipe'>

export type Selection = { kind: 'node' | 'edge'; id: string } | { kind: 'marker'; id: string; edgeId: string } | null

type View = {
  sel: Selection
  select: (s: Selection) => void
  /** Active mode id, or null when the diagram shows all pipes. */
  mode: string | null
  editing: boolean
  /** Ids that stay bright while something is selected. Everything else dims. */
  focus: Set<string> | null
  update: (f: (d: Diagram) => Diagram) => void
  /** In a comparison: the letters of the layouts for each part and pipe that only some layouts have. */
  badges?: Record<string, string>
}

export const ViewContext = createContext<View>({ sel: null, select: () => {}, mode: null, editing: false, focus: null, update: () => {} })

export const updateEdge = (id: string, f: (e: DiagramEdge) => DiagramEdge) => (d: Diagram) => ({
  ...d,
  edges: d.edges.map((e) => (e.id === id ? f(e) : e)),
})

const POS = { top: Position.Top, right: Position.Right, bottom: Position.Bottom, left: Position.Left }
// All ports of a dot sit at its centre, so pipes meet under the dot and the ring around it stays free to drag.
const CENTER = { top: '50%', left: '50%', right: 'auto', bottom: 'auto', transform: 'translate(-50%, -50%)' }
const snap = (v: number) => Math.round(v / 5) * 5
const at = ([x, y]: Pt) => ({ transform: `translate(-50%, -50%) translate(${x}px, ${y}px)` })

export function ComponentNode({ id, data, width, height, selected }: NodeProps<FsNode>) {
  const t = useTr()
  const { editing, focus, badges } = useContext(ViewContext)
  const badge = badges?.[id]
  const def = SYMBOLS[data.symbol]
  const w = (def.resizable && width) || def.w
  const h = (def.resizable && height) || def.h
  const label = def.dot ? '' : t(data.label) || (editing ? t(def.name) : '')
  const detail = def.dot ? '' : t(data.detail)
  return (
    <div className={`sym sym-${data.symbol}${def.accent ? ' accent' : ''}${badge ? ' partial' : ''}${focus && !focus.has(id) && data.symbol !== 'frame' ? ' dim' : ''}`} style={{ width: w, height: h }}>
      {def.resizable && editing && <NodeResizer isVisible={selected} minWidth={40} minHeight={30} />}
      {label && <span className="label">{label}</span>}
      {detail && <span className="detail">{detail}</span>}
      {badge && <span className="badge">{badge}</span>}
      {def.ports.map((port) => (
        <Handle
          key={port.id}
          id={port.id}
          type="source"
          position={POS[port.side]}
          style={
            def.dot
              ? CENTER
              : port.side === 'top' || port.side === 'bottom'
                ? { left: `${port.at * 100}%` }
                : { top: `${port.at * 100}%` }
          }
        />
      ))}
    </div>
  )
}

export function PipeEdge({ id, target, sourceX, sourceY, targetX, targetY, data }: EdgeProps<FsEdge>) {
  const { sel, select, mode, editing, focus, update, badges } = useContext(ViewContext)
  const badge = badges?.[id]
  const selected = sel?.kind === 'edge' && sel.id === id
  const { screenToFlowPosition } = useReactFlow()
  // A pipe into a junction continues on the other side, so it gets no arrowhead.
  const intoJunction = useInternalNode<FsNode>(target)?.data.symbol === 'junction'
  const kind = data?.kind ?? 'flow'
  const inMode = mode === null ? null : Boolean(data?.modes.includes(mode))
  const state = (focus && !focus.has(id)) || inMode === false ? ' dim' : inMode ? ' flowing' : ''
  const pts: Pt[] = [[sourceX, sourceY], ...(data?.points ?? []), [targetX, targetY]]
  // A change to the bends of an auto pipe starts from the bends on screen, and makes the pipe a manual pipe.
  const setPoints = (f: (p: Pt[]) => Pt[]) =>
    update(updateEdge(id, (e) => ({ ...e, data: { ...e.data, route: undefined, points: f(e.data.route === 'auto' ? (data?.points ?? []) : e.data.points) } })))

  const drag = (i: number) => (e: PointerEvent) => {
    if (!e.currentTarget.hasPointerCapture(e.pointerId)) return
    const p = screenToFlowPosition({ x: e.clientX, y: e.clientY })
    setPoints((ps) => ps.map((q, j) => (j === i ? [snap(p.x), snap(p.y)] : q)))
  }

  return (
    <>
      <BaseEdge
        id={id}
        path={toPath(pts)}
        className={`pipe pipe-${kind}${state}${selected ? ' selected' : ''}`}
        // Inline so image export keeps them. It does not copy class styles of SVG paths.
        style={{
          stroke: `var(--${kind})`,
          opacity: state === ' dim' ? 0.15 : undefined,
          strokeDasharray: state === ' flowing' ? '8 6' : kind === 'circulation' ? '6 5' : badge ? '2 5' : undefined,
        }}
        markerEnd={intoJunction ? undefined : `url(#arrow-${kind})`}
        interactionWidth={24}
      />
      <EdgeLabelRenderer>
        {badge && (
          <span className={`badge pipe-badge${state}`} style={at(pointAt(pts, 0.5))}>
            {badge}
          </span>
        )}
        {data?.markers.map((m) => (
          <button
            key={m.id}
            className={`fitting nodrag nopan${state || (focus && !focus.has(m.id) ? ' dim' : '')}${sel?.kind === 'marker' && sel.id === m.id ? ' selected' : ''}`}
            style={at(pointAt(pts, m.t))}
            onClick={() => select({ kind: 'marker', id: m.id, edgeId: id })}
          >
            {m.label}
          </button>
        ))}
        {editing && selected && (
          <>
            {pts.slice(1, -1).map((p, i) => (
              <div
                key={`bend${i}`}
                className="bend nodrag nopan"
                style={at(p)}
                onPointerDown={(e) => e.currentTarget.setPointerCapture(e.pointerId)}
                onPointerMove={drag(i)}
                onDoubleClick={() => setPoints((ps) => ps.filter((_, j) => j !== i))}
              />
            ))}
            {pts.slice(1).map((p, i) => {
              const m: Pt = [snap((p[0] + pts[i][0]) / 2), snap((p[1] + pts[i][1]) / 2)]
              return (
                <button
                  key={`add${i}`}
                  className="add-bend nodrag nopan"
                  style={at(m)}
                  onClick={() => setPoints((ps) => [...ps.slice(0, i), m, ...ps.slice(i)])}
                >
                  +
                </button>
              )
            })}
          </>
        )}
      </EdgeLabelRenderer>
    </>
  )
}

export function ArrowDefs() {
  return (
    <svg width={0} height={0} style={{ position: 'absolute' }}>
      <defs>
        {PIPE_KINDS.map((k) => (
          <marker key={k} id={`arrow-${k}`} viewBox="0 0 10 10" refX={9} refY={5} markerWidth={7} markerHeight={7} orient="auto-start-reverse">
            <path d="M2,1 L9,5 L2,9" fill="none" stroke={`var(--${k})`} strokeWidth={1.6} strokeLinecap="round" strokeLinejoin="round" />
          </marker>
        ))}
      </defs>
    </svg>
  )
}
