import { expect, test } from 'vitest'
import { pointAt, spread, toPath } from './geometry'

test('pointAt walks along all segments', () => {
  const pts: [number, number][] = [[0, 0], [10, 0], [10, 10]]
  expect(pointAt(pts, 0)).toEqual([0, 0])
  expect(pointAt(pts, 0.25)).toEqual([5, 0])
  expect(pointAt(pts, 0.75)).toEqual([10, 5])
  expect(pointAt(pts, 1)).toEqual([10, 10])
})

test('pointAt handles a zero-length pipe', () => {
  expect(pointAt([[3, 4], [3, 4]], 0.5)).toEqual([3, 4])
})

test('toPath', () => {
  expect(toPath([[0, 0], [1, 2]])).toBe('M0,0 L1,2')
})

test('numbers stay clear of the arrow and of each other', () => {
  const [a, b] = spread([0.5, 0.95], 200, false, false).map((t) => t * 200)
  expect(a).toBe(100)
  expect(b).toBe(177)
  const [c, d] = spread([0.8, 0.9], 100, false, false).map((t) => t * 100)
  expect(d).toBeLessThanOrEqual(77)
  expect(d - c).toBeCloseTo(25)
})

test('numbers on a very short pipe stay where they are', () => {
  expect(spread([0.5], 30, false, false)).toEqual([0.5])
})
