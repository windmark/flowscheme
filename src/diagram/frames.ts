import { shapeOf } from '../symbols'
import type { Diagram } from './schema'

/** What a frame carries: parts that lie fully inside it, and the indexes of pipe bends inside it. */
export type Members = { nodes: Set<string>; points: Map<string, number[]> }

/** Contents of a frame. Parts in `skip` move on their own and are left out. */
export function frameMembers(doc: Diagram, frameId: string, skip = new Set<string>()): Members {
  const members: Members = { nodes: new Set(), points: new Map() }
  const f = doc.nodes.find((n) => n.id === frameId)
  if (!f) return members
  const { w, h } = shapeOf(f)
  const inside = (x: number, y: number) => x >= f.position.x && x <= f.position.x + w && y >= f.position.y && y <= f.position.y + h
  for (const n of doc.nodes) {
    const s = shapeOf(n)
    if (n.id !== frameId && !skip.has(n.id) && inside(n.position.x, n.position.y) && inside(n.position.x + s.w, n.position.y + s.h))
      members.nodes.add(n.id)
  }
  for (const e of doc.edges) {
    const idx = e.data.points.flatMap(([x, y], i) => (inside(x, y) ? [i] : []))
    if (idx.length) members.points.set(e.id, idx)
  }
  return members
}

/** Move the members of a frame by [dx, dy]. */
export function moveMembers(doc: Diagram, m: Members, [dx, dy]: [number, number]): Diagram {
  if (!dx && !dy) return doc
  return {
    ...doc,
    nodes: doc.nodes.map((n) => (m.nodes.has(n.id) ? { ...n, position: { x: n.position.x + dx, y: n.position.y + dy } } : n)),
    edges: doc.edges.map((e) => {
      const idx = m.points.get(e.id)
      return idx ? { ...e, data: { ...e.data, points: e.data.points.map(([x, y], i) => (idx.includes(i) ? [x + dx, y + dy] : [x, y])) } } : e
    }),
  }
}
