import { shapeOf, type Port, type Shape, type Side } from '../symbols'
import { withAutoRoutes } from './avoid'
import { frameMembers } from './frames'
import type { Pt } from './geometry'
import { portAt } from './route'
import type { Diagram, DiagramNode } from './schema'

/** Left to right becomes top to bottom. */
const TURN: Record<Side, Side> = { left: 'top', top: 'left', right: 'bottom', bottom: 'right' }
/** The largest size of a turned part. Smaller parts make the whole diagram larger on the screen. */
const MAX_W = 124
const MAX_H = 72
/** Widths of parts whose text is short. */
const WIDTH: Partial<Record<string, number>> = { pump: 76, valve_3way: 76, mixing_valve: 76, heater: 90, tap: 92, expansion_vessel: 96, radiator: 116, floor_heating: 116 }
/** Room for the longest word of a low part, in both languages. A short label stays on one line. */
const textWidth = ({ en = '', de = '' }: DiagramNode['data']['label']) =>
  Math.min(MAX_W, 16 + 7.2 * Math.max(...[en, de].map((s) => (s.length <= 12 ? s.length : Math.max(...s.split(/\s/).map((w) => w.length))))))
/** Smallest height of a part, for two lines of text. */
const MIN_H = 38
/** Free space between two parts above each other, and beside each other. */
const GAP_Y = 44
const GAP_X = 26
/** Free space beside a junction. */
const GAP_DOT = 22
/** Room that a fitting needs on a pipe between two parts. */
const FITTING = 26
/** Smallest distance between two lines that pipes follow. */
const LANE = 16
/** Pipes come closer to the parts than in a wide diagram. */
const SPACE = { margin: 8, stub: 18, shared: 60 }
/** Distance of the outermost port from the corner of its part. */
const CORNER = 12
/** A diagram of this width is large enough on a phone. */
const ENOUGH = 360

type Part = {
  n: DiagramNode
  dot: boolean
  /** Box in the wide diagram. */
  x0: number
  x1: number
  y0: number
  y1: number
  /** Lines of the wide diagram that the ports with pipes sit on. */
  lines: number[]
  w: number
  h: number
  /** Center in the tall diagram. */
  cx: number
  cy: number
}

type Pair = [Part, Part]

/** The longest list of parts from top to bottom sets the height, so a phone scrolls down and not sideways. */
function layout(doc: Diagram, show?: Set<string>): Diagram {
  const parts: Part[] = doc.nodes
    .filter((n) => n.data.symbol !== 'frame')
    .map((n) => {
      const s = shapeOf(n)
      const { x, y } = n.position
      const used = s.ports.filter(
        (p) => (p.side === 'left' || p.side === 'right') && doc.edges.some((e) => (e.source === n.id && e.sourceHandle === p.id) || (e.target === n.id && e.targetHandle === p.id)),
      )
      const lines = s.dot || !used.length ? [y + s.h / 2] : [...new Set(used.map((p) => Math.round(y + p.at * s.h)))].sort((a, b) => a - b)
      return {
        n,
        dot: Boolean(s.dot),
        x0: x,
        x1: x + s.w,
        y0: y,
        y1: y + s.h,
        lines,
        w: s.dot ? s.w : Math.max(WIDTH[n.data.symbol] ?? Math.min(MAX_W, Math.max(s.w, s.h)), s.h > MIN_H ? 0 : Math.round(textWidth(n.data.label))),
        h: s.dot ? s.h : Math.max(MIN_H, Math.min(MAX_H, s.w, s.h)),
        cx: 0,
        cy: 0,
      }
    })
  if (!parts.length) return doc

  // 1. Columns. Each line of the wide diagram gets an x, in the same order. Lines that almost touch are one line.
  const values = [...new Set(parts.flatMap((p) => p.lines))].sort((a, b) => a - b)
  const xOf = new Map<number, number>()
  const natural = new Map(parts.map((p) => [p, p.w]))
  const place = (p: Part) => {
    const xs = p.lines.map((v) => xOf.get(v)!)
    const [a, b] = [xs[0], xs[xs.length - 1]]
    if (!p.dot) p.w = Math.round(Math.max(natural.get(p)!, b - a + 2 * CORNER))
    p.cx = (a + b) / 2
  }
  // Parts above each other in the wide diagram stand beside each other here.
  const pairs = parts.flatMap((a) => parts.filter((b) => a.y1 <= b.y0 && a.x0 < b.x1 && b.x0 < a.x1).map((b): Pair => [a, b]))
  const columns = (stacked: Pair[]) => {
    let x = 0
    values.forEach((v, i) => {
      if (i && v - values[i - 1] > 6) x += Math.min(LANE, v - values[i - 1])
      xOf.set(v, x)
    })
    parts.forEach(place)
    // Push the right part of a pair away until both fit.
    for (let moved = true, n = 0; moved && n < 500; n++) {
      moved = false
      for (const pair of pairs) {
        if (stacked.some((s) => s.includes(pair[0]) && s.includes(pair[1]))) continue
        const [a, b] = pair
        const miss = (a.w + b.w) / 2 + (a.dot || b.dot ? GAP_DOT : GAP_X) - (b.cx - a.cx)
        const from = Math.max(b.lines[0], a.lines[a.lines.length - 1] + 1)
        if (miss < 0.5 || !b.lines.some((v) => v >= from)) continue
        for (const [v, old] of xOf) if (v >= from) xOf.set(v, old + miss)
        parts.forEach(place)
        moved = true
      }
    }
    return Math.max(...parts.map((p) => p.cx + p.w / 2)) - Math.min(...parts.map((p) => p.cx - p.w / 2))
  }

  // 2. Rows, from left to right in the wide diagram. A stacked pair has its own order.
  const byRow = [...parts].sort((a, b) => a.x0 + a.x1 - b.x0 - b.x1)
  const rows = (stacked: Pair[], level = true): number => {
    const rules: { up: Part; down: Part; min: number }[] = []
    byRow.forEach((q, i) =>
      byRow.slice(i + 1).forEach((p) => {
        const step = (p.x0 + p.x1 - q.x0 - q.x1) / 2
        const [up, down] = stacked.find((s) => s.includes(p) && s.includes(q)) ?? [q, p]
        if (Math.abs(p.cx - q.cx) >= (p.w + q.w) / 2 + (p.dot || q.dot ? 12 : GAP_X - 1)) {
          if (step < 3 && level) rules.push({ up: q, down: p, min: 0 }, { up: p, down: q, min: 0 })
          else if (p.dot || q.dot) rules.push({ up: q, down: p, min: Math.min(LANE, step) })
          return
        }
        const pipe = doc.edges.find((e) => (e.source === p.n.id && e.target === q.n.id) || (e.source === q.n.id && e.target === p.n.id))
        rules.push({ up, down, min: (q.h + p.h) / 2 + Math.max(p.dot || q.dot ? GAP_DOT : GAP_Y, (pipe?.data.markers.length ?? 0) * FITTING + 20) })
      }),
    )
    parts.forEach((p) => (p.cy = 0))
    for (let n = 0; n <= parts.length; n++) {
      let moved = false
      for (const r of rules)
        if (r.down.cy < r.up.cy + r.min - 0.01) {
          r.down.cy = r.up.cy + r.min
          moved = true
        }
      if (!moved) return Math.max(...parts.map((p) => p.cy + p.h / 2))
    }
    // Rules in a circle. Without parts on the same level the order may still work.
    return level ? rows(stacked, false) + 1000 : Infinity
  }

  // Put parts below each other instead of beside each other, as long as that makes the diagram narrower.
  const cost = (stacked: Pair[]) => Math.max(columns(stacked), ENOUGH) + rows(stacked) * 0.12
  let stacked: Pair[] = []
  for (let best = cost(stacked); ; ) {
    let next: Pair[] | undefined
    for (const [a, b] of pairs) {
      if (a.dot || b.dot || stacked.some((s) => s.includes(a) && s.includes(b))) continue
      for (const pair of [[a, b], [b, a]] as Pair[]) {
        const c = cost([...stacked, pair])
        if (c < best - 1) [best, next] = [c, [...stacked, pair]]
      }
    }
    if (!next) break
    stacked = next
  }
  cost(stacked)

  // 3. Turned parts. Ports slide along their side to the line of their pipe, so most pipes stay straight.
  const turn = (p: Part): DiagramNode => {
    const old = shapeOf(p.n)
    const position = { x: Math.round(p.cx - p.w / 2), y: Math.round(p.cy - p.h / 2) }
    if (p.dot) return { ...p.n, position }
    const ports: Port[] = old.ports.map((port) => {
      const side = TURN[port.side] === 'top' || TURN[port.side] === 'bottom' ? p.w : p.h
      const line = Math.round(p.n.position.y + port.at * old.h)
      const at = port.side === 'left' || port.side === 'right' ? xOf.get(line) : undefined
      return { ...port, side: TURN[port.side], at: at !== undefined && p.lines.includes(line) ? (Math.round(at) - position.x) / p.w : Math.round(port.at * side) / side }
    })
    const turned: Shape = { w: p.w, h: p.h, ports }
    return { ...p.n, width: undefined, height: undefined, position, data: { ...p.n.data, turned } as DiagramNode['data'] }
  }
  const nodes = parts.map(turn)

  // 4. A frame has its label on the left side, where no pipe crosses it. A frame goes around the parts that it had, if no other part stands between them.
  const box = (n: DiagramNode) => {
    const s = shapeOf(n)
    return [n.position.x, n.position.y, n.position.x + s.w, n.position.y + s.h]
  }
  const frames = doc.nodes.flatMap((f) => {
    if (f.data.symbol !== 'frame') return []
    const ids = frameMembers(doc, f.id).nodes
    const inner = nodes.filter((n) => ids.has(n.id)).map(box)
    if (!inner.length) return []
    const [x0, y0, x1, y1] = [Math.min(...inner.map((b) => b[0])) - 22, Math.min(...inner.map((b) => b[1])) - 12, Math.max(...inner.map((b) => b[2])) + 12, Math.max(...inner.map((b) => b[3])) + 10]
    if (nodes.some((n) => !ids.has(n.id) && box(n)[0] < x1 && box(n)[2] > x0 && box(n)[1] < y1 && box(n)[3] > y0)) return []
    return [{ ...f, width: x1 - x0, height: y1 - y0, position: { x: x0, y: y0 } }]
  })

  return withAutoRoutes({
    ...doc,
    nodes: [...frames, ...nodes],
    edges: doc.edges.filter((e) => !show || show.has(e.id)).map((e) => ({ ...e, data: { ...e.data, points: [], route: 'auto' as const } })),
  }, SPACE)
}

let last: { key: string; view: Diagram } | undefined

/** The tall view of a diagram. A tap changes the document too, but not the layout, so the last layout stays in memory. `show` leaves out other pipes, but every part keeps its place. */
export function tall(doc: Diagram, show?: Set<string>): Diagram {
  const key = JSON.stringify([[...(show ?? [])], doc.nodes.map((n) => [n.id, n.position, n.width, n.height, n.data]), doc.edges.map((e) => [e.id, e.source, e.target, e.sourceHandle, e.targetHandle, e.data])])
  if (last?.key !== key) last = { key, view: layout(doc, show) }
  const { view } = last
  const now = <T extends { id: string }>(old: T[], fresh: T[], keep: (o: T) => Partial<T>) => {
    const by = new Map(fresh.map((x) => [x.id, x]))
    return old.map((o) => ({ ...by.get(o.id)!, ...keep(o) }))
  }
  return {
    ...doc,
    nodes: now(view.nodes, doc.nodes, ({ position, width, height, data }) => ({ position, width, height, data })),
    edges: now(view.edges, doc.edges, ({ data }) => ({ data })),
  }
}

/** All points of a pipe, with both ends. */
export function pipePoints(d: Diagram, e: Diagram['edges'][number]): Pt[] {
  const end = (id: string, port: string | null | undefined) => {
    const n = d.nodes.find((x) => x.id === id)
    const p = n && portAt(n, port)
    return p ? [p.pt] : []
  }
  return [...end(e.source, e.sourceHandle), ...e.data.points, ...end(e.target, e.targetHandle)]
}

/** The rectangle around all parts and pipes. */
export function boundsOf(d: Diagram) {
  const pts = [
    ...d.nodes.flatMap((n) => {
      const s = shapeOf(n)
      return [[n.position.x, n.position.y], [n.position.x + s.w, n.position.y + s.h]]
    }),
    ...d.edges.flatMap((e) => pipePoints(d, e)),
  ]
  const [xs, ys] = [pts.map((p) => p[0]), pts.map((p) => p[1])]
  const [x, y] = [Math.min(...xs), Math.min(...ys)]
  return { x, y, width: Math.max(...xs) - x, height: Math.max(...ys) - y }
}
