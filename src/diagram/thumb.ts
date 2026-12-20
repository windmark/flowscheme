import { SYMBOLS } from '../symbols'
import type { Pt } from './geometry'
import { withAutoRoutes } from './avoid'
import { portAt } from './route'
import type { Diagram, PipeKind } from './schema'

export const THUMB_W = 160
export const THUMB_H = 100

export type Thumb = { frames: string; boxes: string; accent: string; pipes: Partial<Record<PipeKind, string>> }

/** SVG paths of a small preview: parts as plain boxes, pipes as lines, scaled into THUMB_W × THUMB_H. */
export function thumbPaths(doc: Diagram): Thumb {
  const d = withAutoRoutes(doc)
  const boxes = d.nodes
    .filter((n) => n.data.symbol !== 'junction')
    .map((n) => {
      const def = SYMBOLS[n.data.symbol]
      return { n, x: n.position.x, y: n.position.y, w: (def.resizable && n.width) || def.w, h: (def.resizable && n.height) || def.h }
    })
  const pipes = d.edges.flatMap((e) => {
    const [s, t] = [d.nodes.find((n) => n.id === e.source), d.nodes.find((n) => n.id === e.target)]
    const [a, b] = [s && portAt(s, e.sourceHandle), t && portAt(t, e.targetHandle)]
    return a && b ? [{ kind: e.data.kind, pts: [a.pt, ...e.data.points, b.pt] as Pt[] }] : []
  })
  const xs = [...boxes.flatMap((b) => [b.x, b.x + b.w]), ...pipes.flatMap((p) => p.pts.map((q) => q[0]))]
  const ys = [...boxes.flatMap((b) => [b.y, b.y + b.h]), ...pipes.flatMap((p) => p.pts.map((q) => q[1]))]
  const out: Thumb = { frames: '', boxes: '', accent: '', pipes: {} }
  if (!xs.length) return out
  const [x0, y0] = [Math.min(...xs), Math.min(...ys)]
  const [w, h] = [Math.max(...xs) - x0 || 1, Math.max(...ys) - y0 || 1]
  const k = Math.min((THUMB_W - 8) / w, (THUMB_H - 8) / h)
  const [ox, oy] = [(THUMB_W - w * k) / 2, (THUMB_H - h * k) / 2]
  const f = (v: number) => Math.round(v * 10) / 10
  const X = (v: number) => f((v - x0) * k + ox)
  const Y = (v: number) => f((v - y0) * k + oy)
  for (const b of boxes) {
    const r = `M${X(b.x)},${Y(b.y)}h${f(b.w * k)}v${f(b.h * k)}h${-f(b.w * k)}Z`
    if (b.n.data.symbol === 'frame') out.frames += r
    else if (SYMBOLS[b.n.data.symbol].accent) out.accent += r
    else out.boxes += r
  }
  for (const p of pipes) out.pipes[p.kind] = (out.pipes[p.kind] ?? '') + p.pts.map((q, i) => `${i ? 'L' : 'M'}${X(q[0])},${Y(q[1])}`).join('')
  return out
}
