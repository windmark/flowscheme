import { expect, test } from 'vitest'
import example from '../examples/heat-pump.json'
import { Diagram } from './schema'
import { fromFragment, toFragment } from './share'

test('a share link round-trips the diagram', async () => {
  const doc = Diagram.parse(example)
  const hash = await toFragment(doc)
  expect(hash).toMatch(/^#d=1\.[\w-]+$/)
  expect(await fromFragment(hash)).toEqual(doc)
})

test('other fragments are not share links', async () => {
  expect(await fromFragment('')).toBeUndefined()
  expect(await fromFragment('#top')).toBeUndefined()
})

test('a broken link throws', async () => {
  await expect(fromFragment('#d=1.AAAA')).rejects.toThrow()
})
