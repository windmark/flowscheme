import { SYMBOLS, type Side } from '../symbols'
import type { Pt } from './geometry'
import type { DiagramNode } from './schema'

export type PortAt = { pt: Pt; side: Side }

const DIR: Record<Side, Pt> = { top: [0, -1], right: [1, 0], bottom: [0, 1], left: [-1, 0] }
const STUB = 15
const snap = (v: number) => Math.round(v / 5) * 5

/** Position and side of a port in diagram coordinates. */
export function portAt(n: DiagramNode, portId: string | null | undefined): PortAt | undefined {
  const def = SYMBOLS[n.data.symbol]
  const port = def.ports.find((p) => p.id === portId) ?? def.ports[0]
  if (!port) return
  const w = (def.resizable && n.width) || def.w
  const h = (def.resizable && n.height) || def.h
  const { x, y } = n.position
  if (def.dot) return { pt: [x + w / 2, y + h / 2], side: port.side }
  const pt: Record<Side, Pt> = {
    top: [x + port.at * w, y],
    right: [x + w, y + port.at * h],
    bottom: [x + port.at * w, y + h],
    left: [x, y + port.at * h],
  }
  return { pt: pt[port.side], side: port.side }
}

const horizontal = (s: Side) => s === 'left' || s === 'right'

/** Drop repeated points and points in the middle of a straight line. */
function simplify(pts: Pt[]) {
  const out: Pt[] = []
  for (const p of pts) {
    if (out.length && out[out.length - 1][0] === p[0] && out[out.length - 1][1] === p[1]) continue
    const [a, b] = [out[out.length - 2], out[out.length - 1]]
    if (a && ((a[0] === b[0] && b[0] === p[0]) || (a[1] === b[1] && b[1] === p[1]))) out.pop()
    out.push(p)
  }
  return out
}

/** Right-angle bends for a new pipe from port s to port t. The result leaves out both end points. */
export function route(s: PortAt, t: PortAt): Pt[] {
  const ds = DIR[s.side]
  const dt = DIR[t.side]
  const s1: Pt = [snap(s.pt[0] + ds[0] * STUB), snap(s.pt[1] + ds[1] * STUB)]
  const t1: Pt = [snap(t.pt[0] + dt[0] * STUB), snap(t.pt[1] + dt[1] * STUB)]
  // Keep the stub ends on the port lines, so the first and last segments stay straight.
  if (horizontal(s.side)) s1[1] = s.pt[1]
  else s1[0] = s.pt[0]
  if (horizontal(t.side)) t1[1] = t.pt[1]
  else t1[0] = t.pt[0]
  // The middle part runs in the direction the source faces, if the target lies that way.
  const ahead = horizontal(s.side) ? (t1[0] - s1[0]) * ds[0] >= 0 : (t1[1] - s1[1]) * ds[1] >= 0
  const goX = horizontal(s.side) === ahead
  let mid: Pt[]
  if (horizontal(s.side) === horizontal(t.side)) {
    const m = goX ? snap((s1[0] + t1[0]) / 2) : snap((s1[1] + t1[1]) / 2)
    mid = goX ? [[m, s1[1]], [m, t1[1]]] : [[s1[0], m], [t1[0], m]]
  } else {
    mid = [goX ? [t1[0], s1[1]] : [s1[0], t1[1]]]
  }
  return simplify([s.pt, s1, ...mid, t1, t.pt]).slice(1, -1)
}
