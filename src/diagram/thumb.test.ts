import { expect, test } from 'vitest'
import { EXAMPLE } from '../examples'
import { THUMB_H, THUMB_W, thumbPaths } from './thumb'

test('a preview has a path for each kind of element and stays inside its box', () => {
  const t = thumbPaths(EXAMPLE)
  expect(t.frames).toMatch(/^M/)
  expect(t.accent).toMatch(/^M/)
  expect(Object.keys(t.pipes).sort()).toEqual(['cold', 'dhw', 'flow', 'other', 'return'])
  const nums = [t.frames, t.boxes, t.accent, ...Object.values(t.pipes)].join('').match(/-?\d+(\.\d+)?/g)!.map(Number)
  expect(Math.max(...nums)).toBeLessThanOrEqual(Math.max(THUMB_W, THUMB_H))
})

test('an empty diagram gives empty paths', () => {
  expect(thumbPaths({ ...EXAMPLE, nodes: [], edges: [] })).toEqual({ frames: '', boxes: '', accent: '', pipes: {} })
})
