import { SYMBOLS } from '../symbols'
import type { Pt } from './geometry'
import { portAt, route, type PortAt } from './route'
import type { Diagram } from './schema'

/** Free space around each part that pipes keep. */
const MARGIN = 12
/** Straight run out of a port before the first bend. Longer than MARGIN, so it ends outside the free space. */
const STUB = 20
/** Cost of one bend, in units of pipe length. */
const BEND = 60
/** Extra cost per unit of length on a line that an earlier pipe already uses. */
const CROWD = 0.6
/** Distance between pipes that run side by side. */
const GAP = 8

type Rect = [x0: number, y0: number, x1: number, y1: number]
const DIRS: Pt[] = [[1, 0], [0, 1], [-1, 0], [0, -1]]
const SIDE_DIR = { right: 0, bottom: 1, left: 2, top: 3 } as const

const inside = ([x, y]: Pt, r: Rect) => x > r[0] && x < r[2] && y > r[1] && y < r[3]
const uniq = (vs: number[]) => [...new Set(vs.map((v) => Math.round(v)))].sort((a, b) => a - b)

/** Parts that pipes go around: all except frames and junctions, with MARGIN around them. */
function obstacles(d: Diagram): Rect[] {
  return d.nodes.flatMap((n) => {
    const def = SYMBOLS[n.data.symbol]
    if (n.data.symbol === 'frame' || def.dot) return []
    const w = (def.resizable && n.width) || def.w
    const h = (def.resizable && n.height) || def.h
    const { x, y } = n.position
    return [[x - MARGIN, y - MARGIN, x + w + MARGIN, y + h + MARGIN] as Rect]
  })
}

/** A port of a junction: pipes may leave it in any direction. */
type End = PortAt & { any?: boolean }

const stubEnd = (p: End): Pt => {
  if (p.any) return p.pt
  const [dx, dy] = DIRS[SIDE_DIR[p.side]]
  return [p.pt[0] + dx * STUB, p.pt[1] + dy * STUB]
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

  /** Cheapest path from a to b. It leaves a in direction da and enters b in direction db. -1 allows any direction. */
  path(a: Pt, da: number, b: Pt, db: number): Pt[] | undefined {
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
        const crowd = (this.used.get(Math.min(i, j) * 2 + (nd & 1)) ?? 0) * CROWD * len
        const turn = (nd !== dir ? BEND : 0) + (j === ib && db >= 0 && nd !== db ? BEND : 0)
        const nc = c + len + crowd + turn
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

/** Move apart the middle segments of different pipes that lie on the same line. Each list holds all points of one pipe. */
export function nudge(paths: Pt[][]): Pt[][] {
  const out = paths.map((p) => p.map((q) => [...q] as Pt))
  for (const axis of [1, 0]) {
    // Segments between two bends that run along the axis: [pipe, index of first point, line, from, to].
    const segs = out.flatMap((p, pi) =>
      p.slice(2, -1).flatMap((q, k) => {
        const a = p[k + 1]
        if (a[axis] !== q[axis]) return []
        const o = 1 - axis
        return [{ pi, k: k + 1, line: a[axis], lo: Math.min(a[o], q[o]), hi: Math.max(a[o], q[o]) }]
      }),
    )
    const done = new Set<(typeof segs)[number]>()
    for (const s of segs) {
      if (done.has(s)) continue
      const group = [s]
      for (const t of segs)
        if (!group.includes(t) && group.some((g) => g.line === t.line && t.pi !== g.pi && t.lo < g.hi && t.hi > g.lo)) group.push(t)
      group.forEach((g, n) => {
        done.add(g)
        const off = (n - (group.length - 1) / 2) * GAP
        out[g.pi][g.k][axis] = g.line + off
        out[g.pi][g.k + 1][axis] = g.line + off
      })
    }
  }
  return out
}

/** New bends for the given pipes, around all parts. A pipe without a free path gets simple bends. */
export function routePipes(d: Diagram, ids: Iterable<string>): Map<string, Pt[]> {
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
  const grid = new Grid(obstacles(d), [...ends.values()].flatMap(([a, b]) => [stubEnd(a), stubEnd(b)]))
  const full: Pt[][] = []
  const keys: string[] = []
  // Short pipes first: they have the fewest ways to go.
  const order = [...ends].sort(([, [a, b]], [, [c, e]]) => dist(a.pt, b.pt) - dist(c.pt, e.pt))
  for (const [id, [a, b]] of order) {
    const mid = grid.path(stubEnd(a), a.any ? -1 : SIDE_DIR[a.side], stubEnd(b), b.any ? -1 : (SIDE_DIR[b.side] + 2) % 4)
    if (mid) grid.use(mid)
    full.push(simplify([a.pt, ...(mid ?? route(a, b)), b.pt]))
    keys.push(id)
  }
  const nudged = nudge(full)
  return new Map(keys.map((id, i) => [id, nudged[i].slice(1, -1)]))
}

const dist = (a: Pt, b: Pt) => Math.abs(a[0] - b[0]) + Math.abs(a[1] - b[1])

/** The diagram with bends for every pipe marked `route: "auto"`. */
// shortcut: auto pipes ignore the author's bends, use them as waypoints when users want to steer a route.
export function withAutoRoutes(d: Diagram): Diagram {
  const auto = d.edges.filter((e) => e.data.route === 'auto').map((e) => e.id)
  if (!auto.length) return d
  const routes = routePipes(d, auto)
  return { ...d, edges: d.edges.map((e) => (routes.has(e.id) ? { ...e, data: { ...e.data, points: routes.get(e.id)! } } : e)) }
}
