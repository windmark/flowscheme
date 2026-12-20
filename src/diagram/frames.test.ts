import { expect, test } from 'vitest'
import example from '../examples/heat-pump.json'
import { frameMembers, moveMembers } from './frames'
import { Diagram } from './schema'

const doc = Diagram.parse(example)
const pos = (d: Diagram, id: string) => d.nodes.find((n) => n.id === id)!.position
const points = (d: Diagram, id: string) => d.edges.find((e) => e.id === id)!.data.points

test('a frame carries the parts and bends inside it', () => {
  const m = frameMembers(doc, 'indoor')
  expect(m.nodes.has('pc0')).toBe(true)
  expect(m.nodes.has('outdoor')).toBe(false)
  const d = moveMembers(doc, m, [10, 20])
  expect(pos(d, 'buffer')).toEqual({ x: 560, y: 60 })
  expect(pos(d, 'outdoor')).toEqual(pos(doc, 'outdoor'))
  expect(points(d, 'bufret')).toEqual([[545, 156], [545, 320]])
  expect(points(d, 'dhwflow')).toEqual(points(doc, 'dhwflow'))
})

test('parts that move on their own are left out', () => {
  expect(frameMembers(doc, 'indoor', new Set(['pc0'])).nodes.has('pc0')).toBe(false)
})

test('the members stay the same while the frame moves over other parts', () => {
  const m = frameMembers(doc, 'indoor')
  let d = doc
  for (let i = 0; i < 10; i++) d = moveMembers(d, m, [0, 20])
  expect(points(d, 'dhwflow')).toEqual(points(doc, 'dhwflow'))
  expect(pos(d, 'tank')).toEqual(pos(doc, 'tank'))
})
