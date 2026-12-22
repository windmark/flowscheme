export type Pt = [number, number]

export const toPath = (pts: Pt[]) => pts.map(([x, y], i) => `${i ? 'L' : 'M'}${x},${y}`).join(' ')

/** Free length of a pipe before its first number, and before the arrow or the junction at its end. */
const LEAD = 13
const ARROW = 23
const DOT = 18
/** Space for one number. */
const NUMBER = 25

/** Fractions for the numbers on a pipe. They stay close to where they belong, but clear of the arrow, a junction and each other, as far as the pipe is long enough. */
export function spread(ts: number[], length: number, fromDot: boolean, toDot: boolean): number[] {
  const lo = fromDot ? DOT : LEAD
  const hi = length - (toDot ? DOT : ARROW)
  const order = ts.map((_, i) => i).sort((a, b) => ts[a] - ts[b])
  const gap = Math.min(NUMBER, Math.max(0, hi - lo) / Math.max(1, ts.length - 1))
  const out = [...ts]
  let last = -Infinity
  order.forEach((i, n) => {
    const max = hi - gap * (order.length - 1 - n)
    last = Math.max(Math.min(ts[i] * length, max), lo, last + gap)
    out[i] = hi < lo ? ts[i] : last / length
  })
  return out
}

/** Point at fraction t (0..1) of the total length of a polyline. */
export function pointAt(pts: Pt[], t: number): Pt {
  const lens = pts.slice(1).map(([x, y], i) => Math.hypot(x - pts[i][0], y - pts[i][1]))
  let d = t * lens.reduce((a, b) => a + b, 0)
  for (let i = 0; i < lens.length; i++) {
    if (d <= lens[i] && lens[i] > 0) {
      const f = d / lens[i]
      return [pts[i][0] + f * (pts[i + 1][0] - pts[i][0]), pts[i][1] + f * (pts[i + 1][1] - pts[i][1])]
    }
    d -= lens[i]
  }
  return pts[pts.length - 1]
}
