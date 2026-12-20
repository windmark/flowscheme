import { expect, test } from 'vitest'
import example from '../examples/heat-pump.json'
import { Diagram, jsonSchema } from './schema'

test('the example is a valid diagram', () => {
  expect(Diagram.safeParse(example).success).toBe(true)
})

test('rejects duplicate ids, unknown nodes and unknown modes', () => {
  const d = structuredClone(example)
  d.nodes.push(d.nodes[0])
  d.edges[0].target = 'nope'
  d.edges[1].data.modes = ['nope']
  const msgs = Diagram.safeParse(d).error?.issues.map((i) => i.message)
  expect(msgs).toContain('Duplicate id: indoor')
  expect(msgs).toContain('Pipe prim1: unknown node nope')
  expect(msgs).toContain('Pipe prim2: unknown mode nope')
})

test('fills defaults so hand-written JSON stays short', () => {
  const d = Diagram.parse({
    version: 1,
    nodes: [{ id: 'a', position: { x: 0, y: 0 }, data: { symbol: 'pump' } }],
    edges: [{ id: 'e', source: 'a', target: 'a' }],
  })
  expect(d.edges[0]).toMatchObject({ type: 'pipe', data: { kind: 'flow', modes: [], points: [], markers: [] } })
})

test('public/diagram.schema.json is up to date (run npm run schema)', async () => {
  const { default: published } = await import('../../public/diagram.schema.json')
  expect(published).toEqual(jsonSchema())
})
