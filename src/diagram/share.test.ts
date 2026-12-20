import { expect, test } from 'vitest'
import example from '../examples/heat-pump.json'
import { Diagram } from './schema'
import { fromFragment, LinkError, toFragment } from './share'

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

test('a cut-off or changed link is broken', async () => {
  const hash = await toFragment(Diagram.parse(example))
  await expect(fromFragment(hash.slice(0, -40))).rejects.toThrow(new LinkError('broken'))
  await expect(fromFragment('#d=1.!!')).rejects.toThrow(new LinkError('broken'))
})

test('a link with an invalid diagram names the problem', async () => {
  const doc = { ...Diagram.parse(example), edges: [] }
  doc.walkthrough = [{ text: {}, mode: 'nope', focus: [] }]
  await expect(fromFragment(await toFragment(doc))).rejects.toThrow('Step 1: unknown mode nope')
})
