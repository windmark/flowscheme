import { shapeOf, SYMBOLS } from '../symbols'
import type { Pt } from './geometry'
import { portAt, route, type PortAt } from './route'
import type { Diagram } from './schema'

/** `margin`: free space around each part that pipes keep. `stub`: straight run out of a port before the first bend. It is longer than `margin`, so it ends outside the free space. `shared`: extra cost of each step on a line that another pipe uses. */
export type Space = { margin: number; stub: number; shared: number }
const SPACE: Space = { margin: 12, stub: 20, shared: 0 }
/** Cost of one bend, in units of pipe length. */
const BEND = 60
/** Extra cost per unit of length on a line that an earlier pipe already uses. */
const CROWD = 0.6
/** Extra cost of a run through a junction of other pipes. It would look like a connection. */
const FOREIGN = 400
/** Distance between pipes that run side by side. */
const GAP = 8

type Rect = [x0: number, y0: number, x1: number, y1: number]
const DIRS: Pt[] = [[1, 0], [0, 1], [-1, 0], [0, -1]]
const SIDE_DIR = { right: 0, bottom: 1, left: 2, top: 3 } as const

const inside = ([x, y]: Pt, r: Rect) => x > r[0] && x < r[2] && y > r[1] && y < r[3]
const uniq = (vs: number[]) => [...new Set(vs.map((v) => Math.round(v)))].sort((a, b) => a - b)

/** Parts that pipes go around: all except frames and junctions, with a margin around them. */
function obstacles(d: Diagram, margin: number): Rect[] {
  return d.nodes.flatMap((n) => {
    const { w, h, dot } = shapeOf(n)
    if (n.data.symbol === 'frame' || dot) return []
    const { x, y } = n.position
    return [[x - margin, y - margin, x + w + margin, y + h + margin] as Rect]
  })
}

/** A port of a junction: pipes may leave it in any direction. */
type End = PortAt & { any?: boolean }

const stubEnd = (p: End, stub: number): Pt => {
  if (p.any) return p.pt
  const [dx, dy] = DIRS[SIDE_DIR[p.side]]
  return [p.pt[0] + dx * stub, p.pt[1] + dy * stub]
}

/** Binary heap of [cost, state] pairs. */
class Heap {
  private a: [number, number][] = []
  get size() {
    return this.a.length
  }
  push(v: [number, number]) {
    const a = this.a
    a.push(v)
    for (let i = a.length - 1; i > 0; ) {
      const p = (i - 1) >> 1
      if (a[p][0] <= a[i][0]) break
      ;[a[p], a[i]] = [a[i], a[p]]
      i = p
    }
  }
  pop() {
    const a = this.a
    const top = a[0]
    const last = a.pop()!
    if (a.length) {
      a[0] = last
      for (let i = 0; ; ) {
        const [l, r] = [2 * i + 1, 2 * i + 2]
        let m = i
        if (l < a.length && a[l][0] < a[m][0]) m = l
        if (r < a.length && a[r][0] < a[m][0]) m = r
        if (m === i) break
        ;[a[m], a[i]] = [a[i], a[m]]
        i = m
      }
    }
    return top
  }
}

/** A grid of the lines along the edges of the free space, and between them. Pipes run only on these lines. */
class Grid {
  xs: number[]
  ys: number[]
  free: boolean[]
  /** For each point and direction: true if the step to the next point does not cross a part. */
  open: boolean[]
  used = new Map<number, number>()

  constructor(
    private rects: Rect[],
    ends: Pt[],
  ) {
    const mid = (vs: number[]) => vs.slice(1).map((v, i) => (v + vs[i]) / 2)
    const xs = uniq([...rects.flatMap((r) => [r[0], r[2]]), ...ends.map((p) => p[0])])
    const ys = uniq([...rects.flatMap((r) => [r[1], r[3]]), ...ends.map((p) => p[1])])
    this.xs = uniq([...xs, ...mid(xs)])
    this.ys = uniq([...ys, ...mid(ys)])
    const [nx, ny] = [this.xs.length, this.ys.length]
    this.free = Array.from({ length: nx * ny }, (_, i) => !this.blocked([this.xs[(i / ny) | 0], this.ys[i % ny]]))
    this.open = Array.from({ length: nx * ny * 4 }, (_, s) => {
      const n = this.next(s >> 2, s & 3)
      if (n < 0) return false
      const [a, b] = [this.pt(s >> 2), this.pt(n)]
      // Both ends lie outside every part, so the step crosses a part only if its middle lies inside one.
      return !this.blocked([(a[0] + b[0]) / 2, (a[1] + b[1]) / 2])
    })
  }

  blocked = (p: Pt) => this.rects.some((r) => inside(p, r))
  pt = (i: number): Pt => [this.xs[(i / this.ys.length) | 0], this.ys[i % this.ys.length]]
  index = ([x, y]: Pt) => this.xs.indexOf(Math.round(x)) * this.ys.length + this.ys.indexOf(Math.round(y))

  next(i: number, dir: number) {
    const ny = this.ys.length
    const [xi, yi] = [(i / ny) | 0, i % ny]
    const [dx, dy] = DIRS[dir]
    const [x2, y2] = [xi + dx, yi + dy]
    return x2 < 0 || y2 < 0 || x2 >= this.xs.length || y2 >= ny ? -1 : x2 * ny + y2
  }

  /** Cheapest path from a to b. It leaves a in direction da and enters b in direction db. -1 allows any direction. `dots` are junctions of other pipes. */
  path(a: Pt, da: number, b: Pt, db: number, dots: Pt[] = [], shared = 0): Pt[] | undefined {
    const [ia, ib] = [this.index(a), this.index(b)]
    if (ia < 0 || ib < 0) return
    const [bx, by] = b
    const h = (i: number) => {
      const [x, y] = this.pt(i)
      return Math.abs(x - bx) + Math.abs(y - by)
    }
    const cost = new Map<number, number>()
    const prev = new Map<number, number>()
    const heap = new Heap()
    for (const d of da < 0 ? [0, 1, 2, 3] : [da]) {
      cost.set(ia * 4 + d, 0)
      heap.push([h(ia), ia * 4 + d])
    }
    while (heap.size) {
      const [f, s] = heap.pop()
      const [i, dir] = [s >> 2, s & 3]
      const c = cost.get(s)!
      if (f > c + h(i) + 1e-9) continue
      if (i === ib) {
        const out: Pt[] = []
        for (let k: number | undefined = s; k !== undefined; k = prev.get(k)) out.push(this.pt(k >> 2))
        return out.reverse()
      }
      for (let nd = 0; nd < 4; nd++) {
        if ((nd === (dir + 2) % 4 && i !== ia) || !this.open[i * 4 + nd]) continue
        const j = this.next(i, nd)
        if (!this.free[j] && j !== ib) continue
        const [p, q] = [this.pt(i), this.pt(j)]
        const len = Math.abs(p[0] - q[0]) + Math.abs(p[1] - q[1])
        const others = this.used.get(Math.min(i, j) * 2 + (nd & 1)) ?? 0
        const crowd = others * CROWD * len + (others ? shared : 0)
        const hit = dots.some(([x, y]) => Math.max(p[0], q[0]) > x - 8 && Math.min(p[0], q[0]) < x + 8 && Math.max(p[1], q[1]) > y - 8 && Math.min(p[1], q[1]) < y + 8)
        const turn = (nd !== dir ? BEND : 0) + (j === ib && db >= 0 && nd !== db ? BEND : 0)
        const nc = c + len + crowd + turn + (hit ? FOREIGN : 0)
        const ns = j * 4 + nd
        if (nc < (cost.get(ns) ?? Infinity)) {
          cost.set(ns, nc)
          prev.set(ns, s)
          heap.push([nc + h(j), ns])
        }
      }
    }
  }

  /** Count each step of a path, so later pipes prefer other lines. */
  use(pts: Pt[]) {
    for (let k = 1; k < pts.length; k++) {
      const [i, j] = [this.index(pts[k - 1]), this.index(pts[k])]
      const key = Math.min(i, j) * 2 + (pts[k - 1][0] === pts[k][0] ? 1 : 0)
      this.used.set(key, (this.used.get(key) ?? 0) + 1)
    }
  }
}

/** Drop repeated points and points in the middle of a straight line. */
function simplify(pts: Pt[]) {
  const out: Pt[] = []
  for (const p of pts) {
    const [a, b] = [out[out.length - 2], out[out.length - 1]]
    if (b && b[0] === p[0] && b[1] === p[1]) continue
    if (a && ((a[0] === b[0] && b[0] === p[0]) || (a[1] === b[1] && b[1] === p[1]))) out.pop()
    out.push(p)
  }
  return out
}

/** Move apart the middle segments of different pipes that lie on the same line or almost on it. Each list holds all points of one pipe. */
export function nudge(paths: Pt[][]): Pt[][] {
  const out = paths.map((p) => p.map((q) => [...q] as Pt))
  for (const axis of [1, 0]) {
    // Segments that run along the axis. The first and the last one of a pipe belong to a port, so they cannot move.
    const o = 1 - axis
    const segs = out.flatMap((p, pi) =>
      p.slice(1).flatMap((q, k) => {
        const a = p[k]
        if (a[axis] !== q[axis]) return []
        // Where the pipe goes at each end of the segment: -1 or 1 along the other axis.
        const turns = [p[k - 1], p[k + 2]].map((n, i) => (n ? { at: (i ? q : a)[o], dir: Math.sign(n[axis] - a[axis]) } : { at: NaN, dir: 0 }))
        return [{ pi, k, turns, fixed: k === 0 || k === p.length - 2, line: a[axis], lo: Math.min(a[o], q[o]), hi: Math.max(a[o], q[o]) }]
      }),
    )
    type Seg = (typeof segs)[number]
    const meet = (a: Seg, b: Seg) => {
      // A fixed segment may end where another pipe passes, for example at a junction.
      const slack = a.fixed || b.fixed ? 4 : 0
      return Math.abs(a.line - b.line) < GAP - 0.5 && a.pi !== b.pi && a.lo <= b.hi - slack && a.hi >= b.lo + slack
    }
    /** Below 0 if a must lie before b, so that the two pipes neither cross nor touch. */
    const order = (a: Seg, b: Seg) => {
      const pull = (s: Seg, t: Seg) => s.turns.reduce((n, e) => n + (e.at > t.lo - 4 && e.at < t.hi + 4 ? e.dir : 0), 0)
      return pull(a, b) - pull(b, a) || a.line - b.line
    }
    const done = new Set<Seg>()
    for (const s of segs) {
      if (done.has(s) || s.fixed) continue
      const group = [s]
      for (const g of group) for (const t of segs) if (!group.includes(t) && !(g.fixed && t.fixed) && meet(g, t)) group.push(t)
      if (group.length < 2) continue
      group.sort(order)
      const anchor = group.findIndex((g) => g.fixed)
      const line = anchor < 0 ? group.reduce((sum, g) => sum + g.line, 0) / group.length : group[anchor].line
      group.forEach((g, n) => {
        done.add(g)
        if (g.fixed) return
        const at = line + (n - (anchor < 0 ? (group.length - 1) / 2 : anchor)) * GAP
        out[g.pi][g.k][axis] = at
        out[g.pi][g.k + 1][axis] = at
      })
    }
  }
  return out
}

type Step = { x0: number; x1: number; y0: number; y1: number }
const steps = (p: Pt[]): Step[] =>
  p.slice(1).map(([x, y], i) => ({ x0: Math.min(x, p[i][0]), x1: Math.max(x, p[i][0]), y0: Math.min(y, p[i][1]), y1: Math.max(y, p[i][1]) }))

/** Length on which two steps lie on top of each other. */
function onTop(a: Step, b: Step) {
  const [w, h] = [Math.min(a.x1, b.x1) - Math.max(a.x0, b.x0), Math.min(a.y1, b.y1) - Math.max(a.y0, b.y0)]
  return Math.min(w, h) > -3 && Math.max(w, h) > 4 && (a.x1 - a.x0 > 4) === (b.x1 - b.x0 > 4) ? Math.max(w, h) : 0
}

/** New bends for the given pipes, around all parts. A pipe without a free path gets simple bends. */
export function routePipes(d: Diagram, ids: Iterable<string>, { margin, stub, shared } = SPACE): Map<string, Pt[]> {
  const ends = new Map<string, [End, End]>()
  const end = (id: string | undefined, port: string | null | undefined): End | undefined => {
    const n = d.nodes.find((x) => x.id === id)
    const p = n && portAt(n, port)
    return p && { ...p, any: SYMBOLS[n.data.symbol].dot }
  }
  for (const id of ids) {
    const e = d.edges.find((x) => x.id === id)
    const [a, b] = [end(e?.source, e?.sourceHandle), end(e?.target, e?.targetHandle)]
    if (a && b) ends.set(id, [a, b])
  }
  const grid = new Grid(obstacles(d, margin), [...ends.values()].flatMap(([a, b]) => [stubEnd(a, stub), stubEnd(b, stub)]))
  const junctions = d.nodes.filter((n) => SYMBOLS[n.data.symbol].dot).map((n) => ({ id: n.id, pt: portAt(n, null)!.pt }))
  const full: Pt[][] = []
  const keys: string[] = []
  // Short pipes first: they have the fewest ways to go.
  const order = [...ends].sort(([, [a, b]], [, [c, e]]) => dist(a.pt, b.pt) - dist(c.pt, e.pt))
  for (const [id, [a, b]] of order) {
    const e = d.edges.find((x) => x.id === id)!
    const dots = junctions.filter((j) => j.id !== e.source && j.id !== e.target).map((j) => j.pt)
    const mid = grid.path(stubEnd(a, stub), a.any ? -1 : SIDE_DIR[a.side], stubEnd(b, stub), b.any ? -1 : (SIDE_DIR[b.side] + 2) % 4, dots, shared)
    if (mid) grid.use(mid)
    full.push(simplify([a.pt, ...(mid ?? route(a, b)), b.pt]))
    keys.push(id)
  }
  // A moved pipe can land next to another one, so this runs a few times.
  let nudged = full
  for (let i = 0; i < 4; i++) nudged = nudge(nudged)
  // Where a moved pipe hits a part or lies on another pipe, the path from before is better.
  const parts = obstacles(d, -1)
  const faults = (k: number, path: Pt[]) =>
    steps(path).reduce(
      (sum, a) =>
        sum +
        parts.filter((r) => a.x1 > r[0] && a.x0 < r[2] && a.y1 > r[1] && a.y0 < r[3]).length * 1000 +
        nudged.reduce((n, other, i) => n + (i === k ? 0 : steps(other).reduce((m, b) => m + onTop(a, b), 0)), 0),
      0,
    )
  full.forEach((path, k) => {
    if (faults(k, path) < faults(k, nudged[k])) nudged[k] = path
  })
  return new Map(keys.map((id, i) => [id, nudged[i].slice(1, -1)]))
}

const dist = (a: Pt, b: Pt) => Math.abs(a[0] - b[0]) + Math.abs(a[1] - b[1])

/** The diagram with bends for every pipe marked `route: "auto"`. */
// shortcut: auto pipes ignore the author's bends, use them as waypoints when users want to steer a route.
export function withAutoRoutes(d: Diagram, space = SPACE): Diagram {
  const auto = d.edges.filter((e) => e.data.route === 'auto').map((e) => e.id)
  if (!auto.length) return d
  const routes = routePipes(d, auto, space)
  return { ...d, edges: d.edges.map((e) => (routes.has(e.id) ? { ...e, data: { ...e.data, points: routes.get(e.id)! } } : e)) }
}
