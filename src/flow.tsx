import { BaseEdge, EdgeLabelRenderer, Handle, Position, type Edge, type EdgeProps, type Node, type NodeProps } from '@xyflow/react'
import { createContext, useContext } from 'react'
import { PIPE_KINDS, type DiagramEdge, type DiagramNode } from './diagram/schema'
import { pointAt, toPath, type Pt } from './diagram/geometry'
import { useTr } from './i18n'
import { SYMBOLS } from './symbols'

export type FsNode = Node<DiagramNode['data'], 'component'>
export type FsEdge = Edge<DiagramEdge['data'], 'pipe'>

export type Selection = { kind: 'node' | 'edge'; id: string } | { kind: 'marker'; id: string; edgeId: string } | null

/** Selection and active mode. `mode` is null when the diagram shows all pipes. */
export const ViewContext = createContext<{ sel: Selection; select: (s: Selection) => void; mode: string | null }>({
  sel: null,
  select: () => {},
  mode: null,
})

const POS = { top: Position.Top, right: Position.Right, bottom: Position.Bottom, left: Position.Left }

export function ComponentNode({ data, width, height }: NodeProps<FsNode>) {
  const t = useTr()
  const def = SYMBOLS[data.symbol]
  const w = (def.resizable && width) || def.w
  const h = (def.resizable && height) || def.h
  const label = t(data.label)
  return (
    <div className={`sym sym-${data.symbol}`} style={{ width: w, height: h }}>
      <svg width={w} height={h} viewBox={`0 0 ${w} ${h}`}>
        {def.draw(w, h)}
      </svg>
      {label && <div className={def.labelInside ? 'label-in' : 'label'}>{label}</div>}
      {def.ports.map((port) => (
        <Handle
          key={port.id}
          id={port.id}
          type="source"
          position={POS[port.side]}
          style={port.side === 'top' || port.side === 'bottom' ? { left: `${port.at * 100}%` } : { top: `${port.at * 100}%` }}
        />
      ))}
    </div>
  )
}

export function PipeEdge({ id, sourceX, sourceY, targetX, targetY, data, selected }: EdgeProps<FsEdge>) {
  const { sel, select, mode } = useContext(ViewContext)
  const kind = data?.kind ?? 'flow'
  const state = mode === null ? '' : data?.modes.includes(mode) ? ' flowing' : ' dim'
  const pts: Pt[] = [[sourceX, sourceY], ...(data?.points ?? []), [targetX, targetY]]
  return (
    <>
      <BaseEdge
        id={id}
        path={toPath(pts)}
        className={`pipe pipe-${kind}${state}${selected ? ' selected' : ''}`}
        style={{ stroke: `var(--${kind})` }}
        markerEnd={`url(#arrow-${kind})`}
        interactionWidth={24}
      />
      <EdgeLabelRenderer>
        {data?.markers.map((m) => {
          const [x, y] = pointAt(pts, m.t)
          const active = sel?.kind === 'marker' && sel.id === m.id
          return (
            <button
              key={m.id}
              className={`fitting nodrag nopan${state}${active ? ' selected' : ''}`}
              style={{ transform: `translate(-50%, -50%) translate(${x}px, ${y}px)` }}
              onClick={() => select({ kind: 'marker', id: m.id, edgeId: id })}
            >
              {m.label}
            </button>
          )
        })}
      </EdgeLabelRenderer>
    </>
  )
}

export function ArrowDefs() {
  return (
    <svg width={0} height={0} style={{ position: 'absolute' }}>
      <defs>
        {PIPE_KINDS.map((k) => (
          <marker key={k} id={`arrow-${k}`} viewBox="0 0 10 10" refX={9} refY={5} markerWidth={6} markerHeight={6} orient="auto-start-reverse">
            <path d="M0,0 L10,5 L0,10 Z" fill={`var(--${k})`} />
          </marker>
        ))}
      </defs>
    </svg>
  )
}
