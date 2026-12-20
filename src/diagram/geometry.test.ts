import { expect, test } from 'vitest'
import { pointAt, toPath } from './geometry'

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
