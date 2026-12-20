import { expect, test } from 'vitest'
import { route, type PortAt } from './route'

const port = (x: number, y: number, side: PortAt['side']): PortAt => ({ pt: [x, y], side })

test('facing ports on one line need no bend', () => {
  expect(route(port(0, 50, 'right'), port(200, 50, 'left'))).toEqual([])
})

test('facing ports at different heights get a Z shape', () => {
  expect(route(port(0, 50, 'right'), port(200, 150, 'left'))).toEqual([[100, 50], [100, 150]])
})

test('a right port to a top port gets one corner', () => {
  expect(route(port(0, 50, 'right'), port(200, 150, 'top'))).toEqual([[200, 50]])
})

test('a target behind the source goes around through a middle line', () => {
  expect(route(port(200, 50, 'right'), port(0, 150, 'left'))).toEqual([[215, 50], [215, 100], [-15, 100], [-15, 150]])
})

test('every segment is horizontal or vertical', () => {
  const cases: [PortAt, PortAt][] = [
    [port(0, 0, 'bottom'), port(130, 210, 'left')],
    [port(40, 300, 'top'), port(260, 20, 'right')],
    [port(0, 0, 'left'), port(-90, -70, 'bottom')],
  ]
  for (const [s, t] of cases) {
    const pts = [s.pt, ...route(s, t), t.pt]
    pts.slice(1).forEach((p, i) => expect(p[0] === pts[i][0] || p[1] === pts[i][1]).toBe(true))
  }
})
