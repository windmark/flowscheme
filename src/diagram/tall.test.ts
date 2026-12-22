import { expect, test } from 'vitest'
import { COLLECTIONS, loadDiagram } from '../collections'
import { SYMBOLS, shapeOf } from '../symbols'
import { boundsOf, pipePoints, tall } from './tall'

const all = await Promise.all(COLLECTIONS.flatMap((c) => c.entries.map(async (e) => ({ id: e.id, d: tall(await loadDiagram(c, e)) }))))
const box = (n: (typeof all)[number]['d']['nodes'][number]) => {
  const s = shapeOf(n)
  return [n.position.x, n.position.y, n.position.x + s.w, n.position.y + s.h]
}

test.each(all)('$id has no overlapping parts and fits a phone', ({ d }) => {
  const parts = d.nodes.filter((n) => n.data.symbol !== 'frame')
  for (const [i, a] of parts.entries())
    for (const b of parts.slice(i + 1)) {
      const [p, q] = [box(a), box(b)]
      expect(p[0] < q[2] && q[0] < p[2] && p[1] < q[3] && q[1] < p[3], `${a.id} ${b.id}`).toBe(false)
    }
  expect(boundsOf(d).width).toBeLessThan(620)
})

test.each(all)('$id has pipes with right angles that do not cross parts', ({ d }) => {
  const parts = d.nodes.filter((n) => n.data.symbol !== 'frame' && !SYMBOLS[n.data.symbol].dot)
  for (const e of d.edges) {
    const pts = pipePoints(d, e)
    for (let i = 1; i < pts.length; i++) {
      const [[x0, y0], [x1, y1]] = [pts[i - 1], pts[i]]
      expect(Math.min(Math.abs(x0 - x1), Math.abs(y0 - y1)), e.id).toBeLessThan(1.1)
      for (const n of parts) {
        const [a, b, c, f] = box(n)
        expect(Math.max(x0, x1) > a + 1 && Math.min(x0, x1) < c - 1 && Math.max(y0, y1) > b + 1 && Math.min(y0, y1) < f - 1, `${e.id} ${n.id}`).toBe(false)
      }
    }
  }
})

test.each(all)('$id has no pipe through a junction of other pipes', ({ d }) => {
  for (const e of d.edges) {
    const pts = pipePoints(d, e)
    for (const n of d.nodes.filter((x) => SYMBOLS[x.data.symbol].dot && x.id !== e.source && x.id !== e.target))
      for (let i = 1; i < pts.length; i++) {
        const [a, b, c, f] = box(n)
        const [[x0, y0], [x1, y1]] = [pts[i - 1], pts[i]]
        expect(Math.max(x0, x1) > a && Math.min(x0, x1) < c && Math.max(y0, y1) > b && Math.min(y0, y1) < f, `${e.id} ${n.id}`).toBe(false)
      }
  }
})
