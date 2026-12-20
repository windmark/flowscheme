import { expect, test } from 'vitest'
import { nudge, routePipes, withAutoRoutes } from './avoid'
import type { Pt } from './geometry'
import { Diagram } from './schema'

const node = (id: string, x: number, y: number, symbol = 'pump') => ({ id, position: { x, y }, data: { symbol } })
const pipe = (id: string, source: string, target: string, route?: 'auto') => ({
  id,
  source,
  sourceHandle: 'out',
  target,
  targetHandle: 'in',
  data: { route },
})
const doc = (nodes: unknown[], edges: unknown[]) => Diagram.parse({ version: 1, nodes, edges })

// Pumps are 70 × 32, so "out" is at the middle of the right side and "in" at the middle of the left side.
test('a free straight line needs no bend', () => {
  const d = doc([node('a', 0, 0), node('b', 300, 0)], [pipe('p', 'a', 'b')])
  expect(routePipes(d, ['p']).get('p')).toEqual([])
})

test('a pipe goes around a part in its way', () => {
  const d = doc([node('a', 0, 0), node('mid', 140, 0), node('b', 300, 0)], [pipe('p', 'a', 'b')])
  const pts = routePipes(d, ['p']).get('p')!
  expect(pts.length).toBeGreaterThanOrEqual(4)
  // No bend and no segment lies inside the part in the middle, with its margin of 12.
  const all: Pt[] = [[70, 16], ...pts, [300, 16]]
  for (let i = 1; i < all.length; i++) {
    const [[x1, y1], [x2, y2]] = [all[i - 1], all[i]]
    const crosses = Math.max(x1, x2) > 128 && Math.min(x1, x2) < 222 && Math.max(y1, y2) > -12 && Math.min(y1, y2) < 44
    expect(crosses).toBe(false)
  }
})

test('withAutoRoutes changes only pipes marked auto', () => {
  const d = doc([node('a', 0, 0), node('b', 300, 100)], [pipe('p', 'a', 'b', 'auto'), pipe('q', 'a', 'b')])
  const r = withAutoRoutes(d)
  const [[x1, y1], [x2, y2]] = r.edges[0].data.points
  expect([x1 === x2, x1 > 70 && x1 < 300, y1, y2]).toEqual([true, true, 16, 116])
  expect(r.edges[1].data.points).toEqual([])
})

test('nudge moves apart middle segments on one line', () => {
  const a: Pt[] = [[0, 0], [50, 0], [50, 100], [200, 100], [200, 150]]
  const b: Pt[] = [[0, 300], [60, 300], [60, 100], [180, 100], [180, 0]]
  const [na, nb] = nudge([a, b])
  expect(na[2][1]).not.toBe(nb[2][1])
  expect(Math.abs(na[2][1] - nb[2][1])).toBe(8)
  expect(na[0]).toEqual([0, 0])
})
