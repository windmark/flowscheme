import { expect, test } from 'vitest'
import { EXAMPLE, EXAMPLE_VERSION, isOldExample } from '.'

const older = { ...EXAMPLE, nodes: EXAMPLE.nodes.slice(1) }

test('an older copy of the example is detected', () => {
  expect(isOldExample(older, null)).toBe(true)
})

test('the current example, a seen version and other diagrams are not old examples', () => {
  expect(isOldExample(EXAMPLE, null)).toBe(false)
  expect(isOldExample(older, EXAMPLE_VERSION)).toBe(false)
  expect(isOldExample({ ...older, title: { en: 'My house' } }, null)).toBe(false)
})
