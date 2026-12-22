import { expect, test } from 'vitest'
import { asLayout, mergeLayouts, spotlight } from './merge'
import { Diagram } from './schema'

const node = (id: string, x: number, y: number, label = id) => ({ id, position: { x, y }, data: { symbol: 'pump', label: { en: label } } })
const pipe = (id: string, source: string, target: string) => ({ id, source, sourceHandle: 'out', target, targetHandle: 'in' })
const doc = (nodes: unknown[], edges: unknown[]) => Diagram.parse({ version: 1, nodes, edges })

// A: src → dst. B: src → mid → dst, with dst moved right to make room for mid.
const a = doc([node('src', 0, 0), node('dst', 200, 0)], [pipe('p', 'src', 'dst')])
const b = doc([node('src', 0, 0), node('mid', 200, 0), node('dst', 400, 0)], [pipe('p1', 'src', 'mid'), pipe('p2', 'mid', 'dst')])

test('shared parts appear once and know their layouts', () => {
  const m = mergeLayouts([a, b])
  expect(m.doc.nodes.map((n) => n.id)).toEqual(['src', 'dst', 'mid'])
  expect(m.members).toMatchObject({ src: [0, 1], dst: [0, 1], mid: [1], p: [0], p1: [1], p2: [1] })
})

test('parts match by symbol and label when ids differ', () => {
  const c = doc([node('source', 0, 0, 'src'), node('dst', 200, 0)], [pipe('q', 'source', 'dst')])
  const m = mergeLayouts([a, c])
  expect(m.doc.nodes.map((n) => n.id)).toEqual(['src', 'dst'])
  // Same ends and ports: the pipes are one pipe.
  expect(m.doc.edges.map((e) => e.id)).toEqual(['p'])
})

test('a shared part moves to make room that another layout needs', () => {
  const m = mergeLayouts([a, b])
  const at = (id: string) => m.doc.nodes.find((n) => n.id === id)!.position
  expect(at('dst')).toEqual({ x: 400, y: 0 })
  expect(at('mid')).toEqual({ x: 200, y: 0 })
})

test('parts of different layouts in the same place move apart', () => {
  const c = doc([node('src', 0, 0), node('other', 200, 0), node('dst', 400, 0)], [pipe('q1', 'src', 'other'), pipe('q2', 'other', 'dst')])
  const m = mergeLayouts([b, c])
  const [mid, other] = ['mid', 'other'].map((id) => m.doc.nodes.find((n) => n.id === id)!.position)
  expect(Math.abs(mid.y - other.y) >= 32 || Math.abs(mid.x - other.x) >= 70).toBe(true)
})

test('pipes whose ends moved get routed again, other pipes keep their bends', () => {
  const m = mergeLayouts([a, b])
  expect(m.doc.edges.find((e) => e.id === 'p')!.data.route).toBe('auto')
  expect(m.doc.edges.find((e) => e.id === 'p1')!.data.route).toBeUndefined()
})

test('the spotlight holds what sets one layout apart', () => {
  const m = mergeLayouts([a, b])
  expect(spotlight(m, 0)).toMatchObject({ own: [], altered: [], missing: ['mid'] })
  expect(spotlight(m, 1)).toMatchObject({ own: ['mid'], altered: [], missing: [] })
  expect([...spotlight(m, 0).bright].sort()).toEqual(['dst', 'p', 'src'])
  expect(spotlight(m, 1).all.has('p')).toBe(false)
})

test('fittings with the same id in two layouts stay apart, and fittings on a shared pipe belong to both', () => {
  const fitting = (d: Diagram) => ({ ...d, edges: d.edges.map((e) => ({ ...e, data: { ...e.data, markers: [{ id: `m-${e.id === 'p1' ? 'p' : e.id}`, t: 0.5, label: '1', name: {}, explanation: {} }] } })) })
  const m = mergeLayouts([fitting(a), fitting(b)])
  expect(m.members).toMatchObject({ 'm-p~0': [0], 'm-p~1': [1] })
  expect(mergeLayouts([fitting(a), fitting(a)]).members['m-p~0']).toEqual([0, 1])
})

test('a shared part keeps the second line of each layout', () => {
  const tank = (detail: string) => doc([{ id: 't', position: { x: 0, y: 0 }, data: { symbol: 'buffer_tank', label: { en: 'Buffer' }, detail: { en: detail } } }], [])
  const m = mergeLayouts([tank('Series'), tank('Parallel')])
  expect(m.doc.nodes[0].data.detail.en).toBe('Series / Parallel')
  expect(spotlight(m, 1).altered).toEqual(['t'])
  expect(asLayout(m, 1).nodes[0].data.detail.en).toBe('Parallel')
})

test('junctions with different ids stay apart', () => {
  const dot = (id: string, y: number) => doc([node('src', 0, 0), { id, position: { x: 200, y }, data: { symbol: 'junction' } }], [])
  expect(mergeLayouts([dot('j1', 0), dot('j2', 200)]).doc.nodes.map((n) => n.id)).toEqual(['src', 'j1', 'j2'])
})

test('each setup in a comparison has its own numbers', async () => {
  const load = async (id: string) => Diagram.parse((await import(`../../collections/heating-hydraulics/${id}.json`)).default)
  const m = mergeLayouts([await load('hp-air--direct--rad--tank-3way'), await load('hp-air--direct-overflow--rad--tank-3way')])
  for (const k of [0, 1]) {
    const labels = asLayout(m, k).edges.filter((e) => m.members[e.id].includes(k)).flatMap((e) => e.data.markers.map((x) => x.label))
    expect(new Set(labels).size).toBe(labels.length)
  }
})
