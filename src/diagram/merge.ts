import { SYMBOLS } from '../symbols'
import type { Pt } from './geometry'
import { portAt } from './route'
import type { Diagram, DiagramEdge, DiagramNode } from './schema'

/** Space that parts of different layouts keep between them after the merge. */
const GAP = 14

export type Merged = {
  /** One diagram with the parts and pipes of all layouts. Shared parts appear once. */
  doc: Diagram
  /** For each id in doc: the indexes of the layouts that contain it. */
  members: Record<string, number[]>
  /** For each layout: its own texts for each part. A shared part can have another second line in each layout. */
  own: Map<string, DiagramNode['data']>[]
}

type Box = { x: number; y: number; w: number; h: number }
const box = (n: DiagramNode): Box => {
  const def = SYMBOLS[n.data.symbol]
  return { x: n.position.x, y: n.position.y, w: (def.resizable && n.width) || def.w, h: (def.resizable && n.height) || def.h }
}
const center = (n: DiagramNode): Pt => {
  const b = box(n)
  return [b.x + b.w / 2, b.y + b.h / 2]
}
const blocks = (n: DiagramNode) => n.data.symbol !== 'frame' && !SYMBOLS[n.data.symbol].dot

/** Find the same parts in each layout: first by id, then by symbol and label. */
function matchNodes(ds: Diagram[]) {
  const nodes: DiagramNode[] = []
  const members: Record<string, number[]> = {}
  // For each layout: its own node id to the id in the merged diagram.
  const ids = ds.map(() => new Map<string, string>())
  ds.forEach((d, k) => {
    const taken = new Set<string>()
    for (const n of d.nodes) {
      const same = (m: DiagramNode) => !taken.has(m.id) && m.data.symbol === n.data.symbol
      const hit =
        nodes.find((m) => m.id === n.id && same(m)) ??
        nodes.find((m) => same(m) && (m.data.label.en ?? m.data.label.de) === (n.data.label.en ?? n.data.label.de))
      let id = hit?.id
      if (!id) {
        id = nodes.some((m) => m.id === n.id) ? `${n.id}~${k}` : n.id
        nodes.push({ ...n, id })
        members[id] = []
      }
      taken.add(id)
      members[id].push(k)
      ids[k].set(n.id, id)
    }
  })
  return { nodes, members, ids }
}

/**
 * One position for each part.
 * 1. Parts in all layouts start at their place in the first layout. Where another layout moves such a
 *    part right or down to make room, all parts beyond that line move by the same distance.
 * 2. Other parts form groups. A group keeps its shape and its offset from the nearest part that all
 *    layouts have, as in one of its layouts. Out of these layouts, the one with the shortest pipes wins.
 * 3. A group of parts that overlaps other parts moves the shortest way out. Groups in fewer layouts
 *    find their place first.
 */
function place(ds: Diagram[], nodes: DiagramNode[], members: Record<string, number[]>, ids: Map<string, string>[]) {
  const all = (id: string) => members[id].length === ds.length
  const pos = new Map(nodes.map((n) => [n.id, { ...n.position }]))
  const at = (k: number, id: string) => ds[k].nodes.find((m) => ids[k].get(m.id) === id)!.position
  const anchors = nodes.filter((n) => all(n.id))
  for (const axis of ['x', 'y'] as const) {
    const need = anchors
      .map((n) => ({ base: n.position[axis], extra: Math.max(0, ...ds.map((_, k) => at(k, n.id)[axis] - n.position[axis])) }))
      .sort((a, b) => a.base - b.base)
    const shift = (v: number) => Math.max(0, ...need.filter((x) => x.base <= v).map((x) => x.extra))
    for (const n of anchors) pos.get(n.id)![axis] = n.position[axis] + shift(n.position[axis])
  }
  const own = (k: number, id: string) => ds[k].nodes.find((m) => ids[k].get(m.id) === id)!
  const partial = nodes.filter((n) => !all(n.id))
  // Parts with the same layouts that a pipe joins form a group. A group moves as one, so it keeps its shape.
  const group = new Map(partial.map((n) => [n.id, n.id]))
  const root = (id: string): string => (group.get(id) === id ? id : root(group.get(id)!))
  const key = (id: string) => members[id].join(',')
  ds.forEach((d, k) => {
    for (const e of d.edges) {
      const [a, b] = [ids[k].get(e.source)!, ids[k].get(e.target)!]
      if (group.has(a) && group.has(b) && key(a) === key(b)) group.set(root(a), root(b))
    }
  })
  // A frame joins the group of the parts inside it.
  for (const f of partial.filter((n) => n.data.symbol === 'frame')) {
    const k = members[f.id][0]
    const inner = partial.find((n) => {
      if (n === f || key(n.id) !== key(f.id)) return false
      const c = center(own(k, n.id))
      return crosses(c, c, box(own(k, f.id)))
    })
    if (inner) group.set(root(f.id), root(inner.id))
  }
  const groups = new Map<string, DiagramNode[]>()
  for (const n of partial) groups.set(root(n.id), [...(groups.get(root(n.id)) ?? []), n])

  /** The move that places a group as in layout k: the same offset from the nearest shared part. */
  const offset = (k: number, g: DiagramNode[]): Pt => {
    let best: [number, DiagramNode] | undefined
    for (const n of g) {
      const c = center(own(k, n.id))
      for (const m of ds[k].nodes) {
        if (!all(ids[k].get(m.id)!) || !blocks(m)) continue
        const dist = Math.hypot(center(m)[0] - c[0], center(m)[1] - c[1])
        if (!best || dist < best[0]) best = [dist, m]
      }
    }
    if (!best) return [0, 0]
    const a = pos.get(ids[k].get(best[1].id)!)!
    return [a.x - best[1].position.x, a.y - best[1].position.y]
  }
  const put = (k: number, g: DiagramNode[], [dx, dy]: Pt) => {
    for (const n of g) pos.set(n.id, { x: own(k, n.id).position.x + dx, y: own(k, n.id).position.y + dy })
  }
  // Total pipe length from the group to the parts around it, in all layouts.
  const pull = (g: DiagramNode[]) => {
    const inGroup = new Set(g.map((n) => n.id))
    return ds.reduce((sum, d, k) => {
      for (const e of d.edges) {
        const [s, t] = [ids[k].get(e.source)!, ids[k].get(e.target)!]
        if (inGroup.has(s) === inGroup.has(t)) continue
        const [a, b] = [pos.get(s)!, pos.get(t)!]
        sum += Math.abs(a.x - b.x) + Math.abs(a.y - b.y)
      }
      return sum
    }, 0)
  }
  for (const g of groups.values()) put(members[g[0].id][0], g, offset(members[g[0].id][0], g))
  // A group in several layouts takes the place, out of those layouts, with the shortest pipes.
  for (const g of groups.values()) {
    let best: [number, number, Pt] | undefined
    for (const k of members[g[0].id]) {
      const o = offset(k, g)
      put(k, g, o)
      const cost = pull(g)
      if (!best || cost < best[0]) best = [cost, k, o]
    }
    put(best![1], g, best![2])
  }
  const placed = () => nodes.map((n) => ({ ...n, position: pos.get(n.id)! }))
  const order = [...groups.values()].sort((a, b) => members[a[0].id].length - members[b[0].id].length || members[a[0].id][0] - members[b[0].id][0])
  const fixed = anchors.filter(blocks).map((n) => box({ ...n, position: pos.get(n.id)! }))
  const STEPS: Pt[] = [[0, 1], [0, -1], [1, 0], [-1, 0]]
  for (const g of order) {
    const rects = g.filter(blocks).map((n) => box({ ...n, position: pos.get(n.id)! }))
    const hit = (dx: number, dy: number) =>
      rects.flatMap((r) => fixed.filter((f) => r.x + dx < f.x + f.w + GAP && f.x < r.x + dx + r.w + GAP && r.y + dy < f.y + f.h + GAP && f.y < r.y + dy + r.h + GAP).map((f) => [r, f] as const))
    // Try each direction. Move the group until it overlaps nothing, and take the shortest move.
    let best: [number, Pt] = [Infinity, [0, 0]]
    for (const [sx, sy] of STEPS) {
      let dist = 0
      for (let i = 0; i < 30; i++) {
        const over = hit(sx * dist, sy * dist)
        if (!over.length) break
        dist += Math.max(
          ...over.map(([r, f]) =>
            sx > 0 ? f.x + f.w + GAP - (r.x + dist) : sx < 0 ? r.x - dist + r.w + GAP - f.x : sy > 0 ? f.y + f.h + GAP - (r.y + dist) : r.y - dist + r.h + GAP - f.y,
          ),
        )
      }
      if (!hit(sx * dist, sy * dist).length && dist < best[0]) best = [dist, [sx * dist, sy * dist]]
    }
    const [dx, dy] = best[1]
    for (const n of g) pos.set(n.id, { x: pos.get(n.id)!.x + dx, y: pos.get(n.id)!.y + dy })
    fixed.push(...rects.map((r) => ({ ...r, x: r.x + dx, y: r.y + dy })))
  }
  return placed()
}

/** True if a straight segment between two points crosses the inside of the box. */
const crosses = (a: Pt, b: Pt, r: Box) =>
  Math.max(a[0], b[0]) > r.x && Math.min(a[0], b[0]) < r.x + r.w && Math.max(a[1], b[1]) > r.y && Math.min(a[1], b[1]) < r.y + r.h

/** Merge 2 or 3 layouts of the same system into one diagram. */
export function mergeLayouts(ds: Diagram[]): Merged {
  const { nodes, members, ids } = matchNodes(ds)
  const placed = place(ds, nodes, members, ids)
  const byId = new Map(placed.map((n) => [n.id, n]))
  const edges: DiagramEdge[] = []
  const keys = new Map<string, string>()
  ds.forEach((d, k) => {
    const own = new Map(d.nodes.map((n) => [n.id, n]))
    for (const e of d.edges) {
      const [s, t] = [ids[k].get(e.source)!, ids[k].get(e.target)!]
      const key = `${s}.${e.sourceHandle ?? ''}>${t}.${e.targetHandle ?? ''}`
      const hit = keys.get(key)
      if (hit) {
        members[hit].push(k)
        for (const m of edges.find((x) => x.id === hit)!.data.markers) members[m.id].push(k)
        continue
      }
      const id = members[e.id] ? `${e.id}~${k}` : e.id
      keys.set(key, id)
      members[id] = [k]
      // Each layout numbers its fittings from m1, so the layout becomes part of the id.
      const markers = e.data.markers.map((m) => ({ ...m, id: `${m.id}~${k}` }))
      for (const m of markers) members[m.id] = [k]
      // A pipe keeps its bends while both its ends stay where they were and it crosses no part.
      const [ns, nt] = [byId.get(s)!, byId.get(t)!]
      const stays = [[ns, own.get(e.source)!], [nt, own.get(e.target)!]].every(([a, b]) => a.position.x === b.position.x && a.position.y === b.position.y)
      const [ps, pt] = [portAt(ns, e.sourceHandle), portAt(nt, e.targetHandle)]
      const pts: Pt[] = ps && pt ? [ps.pt, ...e.data.points, pt.pt] : []
      const free = placed.every((n) => !blocks(n) || pts.every((p, i) => !i || !crosses(pts[i - 1], p, box(n))))
      const keep = e.data.route !== 'auto' && stays && free
      edges.push({ ...e, id, source: s, target: t, data: { ...e.data, markers, route: keep ? undefined : 'auto', points: keep ? e.data.points : [] } })
    }
  })
  const modes = ds.flatMap((d) => d.modes).filter((m, i, a) => a.findIndex((x) => x.id === m.id) === i)
  const own = ds.map((d, k) => new Map(d.nodes.map((n) => [ids[k].get(n.id)!, n.data])))
  // The second line of a shared part names what each layout has.
  const both = (id: string, lang: 'en' | 'de') => [...new Set(own.flatMap((o) => o.get(id)?.detail[lang] ?? []))].join(' / ') || undefined
  const nodesOut = placed.map((n) => ({ ...n, data: { ...n.data, detail: { en: both(n.id, 'en'), de: both(n.id, 'de') } } }))
  const doc: Diagram = { version: 1, title: ds[0].title, modes, nodes: nodesOut, edges, walkthrough: [], tags: [] }
  return { doc, members, own }
}

/** The merged diagram with the texts of one layout. */
export const asLayout = (m: Merged, k: number): Diagram => ({ ...m.doc, nodes: m.doc.nodes.map((n) => ({ ...n, data: m.own[k].get(n.id) ?? n.data })) })

/** Groups of parts and pipes that only some layouts have, keyed by those layouts, for example "1,2". */
export function differences(m: Merged, layouts: number) {
  const groups = new Map<string, { in: number[]; nodes: string[]; edges: string[] }>()
  const add = (id: string, kind: 'nodes' | 'edges') => {
    const ins = m.members[id]
    if (ins.length === layouts) return
    const key = ins.join(',')
    if (!groups.has(key)) groups.set(key, { in: ins, nodes: [], edges: [] })
    groups.get(key)![kind].push(id)
  }
  m.doc.nodes.forEach((n) => add(n.id, 'nodes'))
  m.doc.edges.forEach((e) => add(e.id, 'edges'))
  return [...groups.values()].sort((a, b) => a.in.length - b.in.length || a.in[0] - b.in[0])
}
