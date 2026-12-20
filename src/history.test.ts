import { expect, test } from 'vitest'
import { History, snapshot } from './history'

test('undo and redo walk the stack, and a new push clears redo', () => {
  const h = new History('a')
  expect(h.push('a')).toBe(false)
  h.push('b')
  h.push('c')
  expect(h.undo()).toBe('b')
  expect(h.undo()).toBe('a')
  expect(h.undo()).toBeUndefined()
  expect(h.redo()).toBe('b')
  h.push('d')
  expect(h.redo()).toBeUndefined()
  expect(h.current).toBe('d')
})

test('snapshot ignores selection and measurements', () => {
  expect(snapshot({ id: 'a', selected: true, measured: { width: 1 } })).toBe(snapshot({ id: 'a' }))
})
